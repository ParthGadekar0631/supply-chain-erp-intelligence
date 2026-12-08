"""Validate the exported source tables independently of the simulation."""
from pathlib import Path

import pandas as pd

PAIR = ["product_id", "warehouse_id"]
GRAIN = PAIR + ["snapshot_date"]
KEYS = {"dim_product": ["product_id"], "dim_warehouse": ["warehouse_id"],
        "dim_supplier": ["supplier_id"], "purchase_line": ["po_line_id"],
        "sales_line": ["order_line_id"], "procurement_event": ["event_id"],
        "opening_inventory": PAIR, "inventory_daily": GRAIN}
FIELDS = {
    "dim_product": "category standard_cost active_from supplier_id",
    "dim_supplier": "name default_lead_days",
    "dim_warehouse": "region",
    "opening_inventory": "opening_qty",
    "inventory_daily": "on_hand_qty on_order_qty backorder_qty",
    "procurement_event": "po_line_id stage event_ts actor_role",
    "purchase_line": "product_id warehouse_id supplier_id order_date promised_date ordered_qty receipt_date received_qty",
    "sales_line": "product_id warehouse_id order_date promised_date ordered_qty delivered_date delivered_qty",
}
ROLES = {"requested": "requester", "approved": "approver", "ordered": "buyer",
         "received": "receiving"}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def validate(directory: Path) -> dict:
    tables = {name: pd.read_csv(directory / f"{name}.csv") for name in KEYS}
    for name, frame in tables.items():
        key = KEYS[name]
        missing = set(key + FIELDS[name].split()).difference(frame.columns)
        require(not missing, f"{name}: missing columns {sorted(missing)}")
        require(len(frame) > 0 and not frame.duplicated(key).any(), f"{name}: empty or duplicate keys")
        required = frame.drop(columns=["receipt_date", "delivered_date"], errors="ignore")
        require(not required.isna().any().any(), f"{name}: missing required value")
        for col in ("product_id", "supplier_id", "warehouse_id"):
            if col in frame:
                dim = "dim_" + col.removesuffix("_id")
                require(frame[col].isin(tables[dim][col]).all(), f"{name}: unknown {col}")
        for col in frame.filter(regex=r"(_qty|_days)$"):
            values = frame[col]
            require(pd.api.types.is_integer_dtype(values) and values.ge(0).all(),
                    f"{name}.{col}: expected nonnegative integers")
        for col in frame.filter(regex=r"(_date|active_from)$"):
            require(frame[col].dropna().astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}").all(),
                    f"{name}.{col}: invalid date format")
            pd.to_datetime(frame[col], format="%Y-%m-%d", errors="raise")
    require(tables["dim_product"].active_from.le("2025-01-01").all(), "expected full-year active products")
    require(tables["dim_product"].standard_cost.gt(0).all(), "invalid standard cost")
    require(tables["dim_supplier"].default_lead_days.gt(0).all(), "invalid lead time")
    po, sales = tables["purchase_line"], tables["sales_line"]
    for lines, stamp, units in [(po, "receipt_date", "received_qty"),
                                 (sales, "delivered_date", "delivered_qty")]:
        closed = lines[stamp].notna()
        require(lines.order_date.between("2025-01-01", "2025-12-31").all()
                and lines.promised_date.ge(lines.order_date).all(), "invalid order or promise date")
        require(lines.ordered_qty.gt(0).all() and lines[units].le(lines.ordered_qty).all()
                and closed.equals(lines[units].gt(0)), f"invalid {units} or missing {stamp}")
        actual_dates = lines.loc[closed, stamp].astype(str)
        require(actual_dates.ge(lines.loc[closed, "order_date"]).all()
                and actual_dates.le("2025-12-31").all(), f"invalid {stamp}")
    events = tables["procurement_event"]
    require(events.po_line_id.isin(po.po_line_id).all()
            and events.stage.map(ROLES).eq(events.actor_role).all(), "invalid procurement event")
    timestamps = pd.to_datetime(events.event_ts, utc=True, errors="raise")
    stages = events.assign(ts=timestamps).pivot(index="po_line_id", columns="stage", values="ts")
    stages = stages.reindex(index=po.po_line_id, columns=list(ROLES))
    dates = po.set_index("po_line_id").reindex(stages.index)
    require((stages.requested <= stages.approved).all() and (stages.approved <= stages.ordered).all()
            and stages.ordered.dt.strftime("%Y-%m-%d").eq(dates.order_date).all(),
            "missing or out-of-sequence procurement stages")
    received = pd.to_datetime(stages.received, utc=True)
    closed = dates.receipt_date.notna()
    require(received.notna().equals(closed)
            and received[closed].dt.strftime("%Y-%m-%d").eq(dates.receipt_date[closed]).all()
            and (received[closed] >= stages.ordered[closed]).all(), "receipt event mismatch")

    calendar = pd.date_range("2025-01-01", "2025-12-31").strftime("%Y-%m-%d")
    pairs = pd.MultiIndex.from_product([tables["dim_product"].product_id,
                                        tables["dim_warehouse"].warehouse_id], names=PAIR)
    opening = tables["opening_inventory"].set_index(PAIR).opening_qty
    require(opening.index.sort_values().equals(pairs.sort_values()), "opening coverage mismatch")
    inventory = tables["inventory_daily"].set_index(GRAIN).sort_index()
    expected = pd.MultiIndex.from_product([pairs.levels[0], pairs.levels[1], calendar], names=GRAIN)
    require(inventory.index.equals(expected), "daily coverage mismatch")

    def daily(lines: pd.DataFrame, when: str, quantity: str) -> pd.Series:
        totals = lines.groupby(PAIR + [when])[quantity].sum()
        return totals.rename_axis(GRAIN).reindex(expected, fill_value=0)

    receipts = daily(po, "receipt_date", "received_qty")
    shipments = daily(sales, "delivered_date", "delivered_qty")
    movements = {"on_hand_qty": receipts - shipments,
                 "on_order_qty": daily(po, "order_date", "ordered_qty") - daily(po, "receipt_date", "ordered_qty"),
                 "backorder_qty": daily(sales, "order_date", "ordered_qty") - daily(sales, "delivered_date", "ordered_qty")}
    for col, changes in movements.items():
        closing = changes.groupby(level=PAIR).cumsum()
        if col == "on_hand_qty":
            closing += opening.reindex(expected.droplevel("snapshot_date")).to_numpy()
        mismatches = closing.ne(inventory[col])
        require(not mismatches.any(), f"{col}: {mismatches.sum()} daily balance mismatches")
    ending = inventory.xs(calendar[-1], level="snapshot_date")
    return {"rows": {name: len(frame) for name, frame in tables.items()},
            "as_of": calendar[-1], "daily_balances_checked_per_measure": len(inventory),
            "opening_units": int(opening.sum()), "received_units": int(receipts.sum()),
            "shipped_units": int(shipments.sum()), "closing_units": int(ending.on_hand_qty.sum()),
            "closing_open_purchase_units": int(ending.on_order_qty.sum()),
            "closing_open_sales_units": int(ending.backorder_qty.sum()), "status": "pass"}

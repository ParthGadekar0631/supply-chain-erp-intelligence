from pathlib import Path

import pandas as pd
import pytest

from src.validation import validate


@pytest.fixture
def sources(tmp_path):
    def write(name, columns, rows):
        pd.DataFrame(rows, columns=columns.split()).to_csv(tmp_path / f"{name}.csv", index=False)

    write("dim_product", "product_id category standard_cost active_from supplier_id",
          [("P1", "Tools", 5, "2025-01-01", "V1")])
    write("dim_warehouse", "warehouse_id region", [("W1", "West")])
    write("dim_supplier", "supplier_id name default_lead_days", [("V1", "Fixture", 2)])
    write("opening_inventory", "product_id warehouse_id opening_qty", [("P1", "W1", 3)])
    for path in (Path(__file__).parent / "fixtures").glob("*_line.csv"):
        (tmp_path / path.name).write_bytes(path.read_bytes())
    events = []
    for po, ordered in [("PO1", "2025-01-02"), ("PO2", "2025-12-28")]:
        for hour, stage, role in [(7, "requested", "requester"), (8, "approved", "approver"),
                                  (9, "ordered", "buyer")]:
            events.append((po + stage, po, stage, f"{ordered}T{hour:02}:00:00Z", role))
    events.append(("R1", "PO1", "received", "2025-01-04T10:00:00Z", "receiving"))
    write("procurement_event", "event_id po_line_id stage event_ts actor_role", events)
    rows = []
    for dt in pd.date_range("2025-01-01", "2025-12-31"):
        d = dt.dayofyear
        on_hand = 3 if d < 3 else (0 if d == 3 else 5)
        on_order = 6 if d in (2, 3) else (7 if d >= 362 else 0)
        backlog = 4 if d == 2 else (8 if d >= 364 else 0)
        rows.append((dt.date(), "P1", "W1", on_hand, on_order, backlog))
    write("inventory_daily", "snapshot_date product_id warehouse_id on_hand_qty on_order_qty backorder_qty", rows)
    return tmp_path


def test_short_closures_and_open_lines(sources):
    result = validate(sources)
    assert result["closing_units"] == 5
    assert result["closing_open_purchase_units"] == 7
    assert result["closing_open_sales_units"] == 8


@pytest.mark.parametrize("column", ["on_hand_qty", "on_order_qty", "backorder_qty"])
def test_intermediate_balance_corruption(sources, column):
    path = sources / "inventory_daily.csv"
    df = pd.read_csv(path)
    df.loc[2, column] += 1
    df.to_csv(path, index=False)
    with pytest.raises(ValueError, match=column):
        validate(sources)

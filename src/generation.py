"""Generate fictional ERP source rows in business-date order."""
from collections import defaultdict, deque
from datetime import date, timedelta
from itertools import product
from random import Random

import pandas as pd

START = date(2025, 1, 1)
DAYS = 365


def day(offset: int) -> str:
    return (START + timedelta(days=offset)).isoformat()


def generate(seed: int) -> dict[str, pd.DataFrame]:
    rng = Random(seed)
    suppliers = [{"supplier_id": f"V{i:02}", "name": f"Supplier {i:02}",
                  "default_lead_days": rng.randint(5, 16)} for i in range(1, 13)]
    warehouses = [{"warehouse_id": f"W{i}", "region": region}
                  for i, region in enumerate(("East", "Central", "West"), 1)]
    products = [{"product_id": f"P{i:03}", "category": ("Tools", "Parts", "Supplies")[i % 3],
                 "standard_cost": rng.randint(500, 8500) / 100, "active_from": day(0),
                 "supplier_id": suppliers[i % 12]["supplier_id"]} for i in range(1, 101)]
    pairs = list(product([p["product_id"] for p in products],
                         [w["warehouse_id"] for w in warehouses]))
    stock = {pair: rng.randint(8, 75) for pair in pairs}
    opening = [{"product_id": p, "warehouse_id": w, "opening_qty": q}
               for (p, w), q in stock.items()]
    lead = {s["supplier_id"]: s["default_lead_days"] for s in suppliers}
    vendor = {p["product_id"]: p["supplier_id"] for p in products}
    purchases, events, sales, snapshots = [], [], [], []
    receipts, purchase_starts, sales_starts, eligible = (defaultdict(list) for _ in range(4))
    roles = {"requested": "requester", "approved": "approver", "ordered": "buyer",
             "received": "receiving"}

    for i in range(1500):
        p, w = pair = rng.choice(pairs)
        requested = rng.randrange(DAYS - 7)
        ordered = requested + rng.randint(1, 6)
        promised = ordered + lead[vendor[p]]
        actual = promised + rng.randint(-2, 4) + (4 if vendor[p] == "V03" else 0)
        qty = rng.randint(18, 48)
        received = qty - (rng.randint(1, 5) if rng.random() < .09 else 0)
        po = f"PO{i+1:05}"
        stages = [("requested", requested, 8), ("approved", ordered - 1, 14),
                  ("ordered", ordered, 9)]
        purchase_starts[ordered].append((pair, qty))
        if actual < DAYS:
            receipts[actual].append((pair, qty, received))
            stages.append(("received", actual, 10))
        purchases.append(dict(po_line_id=po, product_id=p, warehouse_id=w, supplier_id=vendor[p],
                              order_date=day(ordered), promised_date=day(promised), ordered_qty=qty,
                              receipt_date=day(actual) if actual < DAYS else None,
                              received_qty=received if actual < DAYS else 0))
        for stage, offset, hour in stages:
            events.append(dict(event_id=f"{po}-{stage}", po_line_id=po, stage=stage,
                               event_ts=f"{day(offset)}T{hour:02}:00:00Z", actor_role=roles[stage]))

    for i in range(8000):
        p, w = pair = rng.choice(pairs)
        ordered = rng.randrange(273, DAYS) if rng.random() < .18 else rng.randrange(DAYS)
        promised = ordered + rng.randint(1, 4)
        ready = promised + rng.randint(-1, 2)
        qty = rng.randint(1, 10)
        line = dict(order_line_id=f"SO{i+1:05}", product_id=p, warehouse_id=w,
                    order_date=day(ordered), promised_date=day(promised), ordered_qty=qty,
                    delivered_date=None, delivered_qty=0)
        sales.append(line)
        sales_starts[ordered].append((pair, qty))
        eligible[ready].append((pair, line))

    on_order, backlog = defaultdict(int), defaultdict(int)
    queue = defaultdict(deque)
    for offset in range(DAYS):
        today = day(offset)
        for pair, qty in purchase_starts[offset]:
            on_order[pair] += qty
        for pair, qty, actual_qty in receipts[offset]:
            on_order[pair] -= qty
            stock[pair] += actual_qty
        for pair, qty in sales_starts[offset]:
            backlog[pair] += qty
        for pair, line in eligible[offset]:
            queue[pair].append(line)
        for pair in pairs:
            while queue[pair] and stock[pair]:
                line = queue[pair].popleft()
                shipped = min(line["ordered_qty"], stock[pair])
                line.update(delivered_date=today, delivered_qty=shipped)
                stock[pair] -= shipped
                backlog[pair] -= line["ordered_qty"]
            snapshots.append(dict(snapshot_date=today, product_id=pair[0], warehouse_id=pair[1],
                                  on_hand_qty=stock[pair], on_order_qty=on_order[pair],
                                  backorder_qty=backlog[pair]))
    return {name: pd.DataFrame(rows) for name, rows in dict(
        dim_product=products, dim_supplier=suppliers, dim_warehouse=warehouses,
        opening_inventory=opening, purchase_line=purchases, sales_line=sales,
        procurement_event=events, inventory_daily=snapshots).items()}

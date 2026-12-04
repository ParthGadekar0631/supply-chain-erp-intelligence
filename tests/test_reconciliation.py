"""Compare the reference build with a second calculation directly from CSV rows."""
import csv

import duckdb

from main import run
from src.models import SQL


def raw_counts(path, date_column, qty_column, start, cutoff, warehouse):
    closed = passed = overdue = 0
    with path.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            if warehouse and row["warehouse_id"] != warehouse:
                continue
            promise = row["promised_date"]
            if not start <= promise <= cutoff or row["order_date"] > cutoff:
                continue
            actual = row[date_column]
            if actual and actual <= cutoff:
                closed += 1
                full = not qty_column or row[qty_column] == row["ordered_qty"]
                passed += actual <= promise and full
            else:
                overdue += promise < cutoff
    return closed, passed, overdue


def test_seeded_sample_matches_source_csv(tmp_path):
    run("generate", tmp_path, 42)
    result = run("build", tmp_path, 42)
    raw = tmp_path / "raw" / "seed-42"
    query = (SQL / "reconciliation.sql").read_text(encoding="utf-8")
    with duckdb.connect(result["database"], read_only=True) as db:
        for start, cutoff, warehouse in [("2025-01-01", "2025-12-31", None),
                                          ("2025-11-01", "2025-11-30", "W1")]:
            params = dict(start=start, cutoff=cutoff, warehouse=warehouse)
            observed = db.execute(query, params).fetchone()
            expected = raw_counts(raw / "sales_line.csv", "delivered_date", "delivered_qty",
                                  start, cutoff, warehouse)
            expected += raw_counts(raw / "purchase_line.csv", "receipt_date", None,
                                   start, cutoff, warehouse)
            assert observed[:6] == expected
            assert observed[6:] == (100 * expected[1] / expected[0], 100 * expected[4] / expected[3])

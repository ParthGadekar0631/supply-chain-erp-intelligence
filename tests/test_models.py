import duckdb
import pytest

from src.models import build


@pytest.fixture
def model(sources, tmp_path):
    target = tmp_path / "fixture.duckdb"
    build(sources, target)
    with duckdb.connect(str(target)) as db:
        yield db


def test_fulfillment_cutoff_and_eligibility(model):
    model.execute("""
        INSERT INTO sales_line VALUES
        ('early','P1','W1','2025-01-01','2025-01-03',2,'2025-01-02',2),
        ('exact','P1','W1','2025-01-01','2025-01-03',2,'2025-01-03',2),
        ('late','P1','W1','2025-01-01','2025-01-02',2,'2025-01-04',2)
    """)
    assert model.execute("""
        SELECT count(*), count(otif), sum(otif::INT), sum(open_overdue::INT),
               sum(partial_delivery::INT)
        FROM fulfillment_at(DATE '2025-01-03')
    """).fetchone() == (4, 3, 2, 1, 1)
    assert model.execute("""
        SELECT completed, otif, delivered_qty, open_overdue FROM fulfillment_at(DATE '2025-01-02')
        WHERE order_line_id = 'late'
    """).fetchone() == (False, None, 0, False)
    assert model.execute("""
        SELECT completed, otif, open_overdue FROM mart_fulfillment WHERE order_line_id = 'late'
    """).fetchone() == (True, False, False)
    assert model.execute("SELECT rate_pct(0,0), rate_pct(1,4)").fetchone() == (None, 25)


def test_supplier_commitments(model):
    model.execute("""
        INSERT INTO purchase_line VALUES
        ('early','P1','W1','V1','2025-01-01','2025-01-03',2,'2025-01-02',2),
        ('late','P1','W1','V1','2025-01-01','2025-01-02',2,'2025-01-04',2)
    """)
    assert model.execute("""
        SELECT po_line_id, on_time, partial_receipt, open_overdue, receipt_variance_days
        FROM mart_supplier ORDER BY po_line_id
    """).fetchall() == [
        ("PO1", True, True, False, 0), ("PO2", None, False, True, None),
        ("early", True, False, False, -1), ("late", False, False, False, 2)]
    assert model.execute("""
        SELECT received_qty, receipt_date, open_overdue FROM supplier_at(DATE '2025-01-03')
        WHERE po_line_id='late'
    """).fetchone() == (0, None, True)


def test_process_and_inventory_grains(model):
    assert model.execute("""
        SELECT approval_hours, order_to_receipt_days FROM procurement_at(DATE '2025-01-03')
    """).fetchone() == (1, None)
    assert model.execute("SELECT count(*) FROM mart_procurement_cycle").fetchone() == (2,)
    assert model.execute("SELECT count(*) FROM dim_calendar").fetchone() == (365,)
    assert model.execute("""
        SELECT inventory_position, inventory_value, stockout FROM mart_inventory
        WHERE snapshot_date=DATE '2025-12-31'
    """).fetchone() == (4, 25, False)

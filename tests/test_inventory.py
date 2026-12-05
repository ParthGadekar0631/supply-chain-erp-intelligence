from datetime import date

import duckdb
import pandas as pd
import pytest

from src.models import build
from src.scenario import export_scenario


@pytest.fixture
def inventory_db(sources, tmp_path):
    path = tmp_path / "test.duckdb"
    build(sources, path)
    return path


def test_demand_window_and_reorder_boundary(inventory_db):
    with duckdb.connect(str(inventory_db)) as db:
        # Four units already ordered Jan 2. The Jan 31 order is outside its own window.
        db.execute("""
            INSERT INTO sales_line VALUES
            ('start','P1','W1','2025-01-01','2025-01-01',56,NULL,0),
            ('today','P1','W1','2025-01-31','2025-02-01',90,NULL,0)
        """)
        row = db.execute("""
            SELECT observed_days, mean_daily_demand, days_of_supply, inventory_position,
                   reorder_point, scenario_reorder_point, scenario_flag
            FROM inventory_scenario(DATE '2025-01-31', 1, 1)
        """).fetchone()
        assert row == (30, 2, 2.5, 5, 14, 5, True)
        assert db.execute("""
            SELECT mean_daily_demand FROM mart_inventory WHERE snapshot_date='2025-02-01'
        """).fetchone()[0] == pytest.approx(94 / 30)
        assert db.execute("""
            SELECT observed_days, days_of_supply, reorder_flag, scenario_flag
            FROM inventory_scenario(DATE '2025-01-30', 10, 1)
        """).fetchone() == (29, None, None, None)
        assert db.execute("""
            SELECT mean_daily_demand, days_of_supply, reorder_point, excess_units,
                   zero_demand_stock_units FROM mart_inventory WHERE snapshot_date='2025-04-01'
        """).fetchone() == (0, None, 10, None, 5)


def test_lead_history_weights_receipts_and_excludes_future(inventory_db):
    with duckdb.connect(str(inventory_db)) as db:
        db.execute("UPDATE dim_supplier SET default_lead_days=9")
        db.execute("""
            INSERT INTO purchase_line VALUES
            ('same_day','P1','W1','V1','2025-01-01','2025-01-04',1,'2025-01-04',1),
            ('later','P1','W1','V1','2025-01-01','2025-01-08',1,'2025-01-08',1)
        """)
        assert db.execute("""
            SELECT lead_days, used_default_lead FROM mart_inventory
            WHERE snapshot_date IN ('2025-01-03','2025-01-04','2025-01-08') ORDER BY snapshot_date
        """).fetchall() == [(9, True), (2.5, False), (4, False)]
        point, scenario = db.execute("""
            SELECT reorder_point, scenario_reorder_point FROM inventory_scenario('2025-01-31', 20, 1.5)
        """).fetchone()
        assert point == pytest.approx(4 / 30 * 4 + 10)
        assert scenario == pytest.approx(4 / 30 * 6 + 20)


def test_safety_stock_export_and_invalid_inputs(inventory_db, tmp_path):
    path = tmp_path / "scenario.csv"
    cutoff = date(2025, 1, 31)
    low = export_scenario(inventory_db, path, cutoff, 0, 1)
    high = export_scenario(inventory_db, path, cutoff, 20, 1)
    assert low["scenario_flags"] == 0 and high["scenario_flags"] == 1
    assert pd.read_csv(path).iloc[0].scenario_flag
    verified = path.read_bytes()
    for safety, multiplier in [(-1, 1), (10, -1), (10, float("nan"))]:
        with pytest.raises(ValueError):
            export_scenario(inventory_db, path, cutoff, safety, multiplier)
    assert path.read_bytes() == verified

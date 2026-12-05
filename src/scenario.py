"""Export one day's baseline and alternative replenishment decisions."""
import math
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb


def export_scenario(database: Path, output: Path, cutoff: date, safety_stock: int,
                    lead_multiplier: float) -> dict:
    if safety_stock < 0 or not math.isfinite(lead_multiplier) or lead_multiplier < 0:
        raise ValueError("Safety stock and the lead-time multiplier must be finite and nonnegative.")
    with duckdb.connect(str(database), read_only=True) as db:
        rows = db.execute("""
            SELECT snapshot_date, warehouse_id, product_id, category, supplier_id,
                   on_hand_qty, on_order_qty, backorder_qty, inventory_position, observed_days,
                   mean_daily_demand, days_of_supply, lead_days, used_default_lead, safety_stock,
                   reorder_point, reorder_flag, scenario_lead_multiplier, scenario_lead_days,
                   scenario_safety_stock, scenario_reorder_point, scenario_flag
            FROM inventory_scenario(?, ?, ?) ORDER BY warehouse_id, product_id
        """, [cutoff, safety_stock, lead_multiplier]).fetchdf()
    if rows.empty:
        raise ValueError(f"No inventory snapshots available for {cutoff}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / "scenario.csv"
        rows.to_csv(staged, index=False, lineterminator="\n")
        staged.replace(output)
    baseline = rows["reorder_flag"]
    scenario = rows["scenario_flag"]
    return {"output": str(output), "positions": len(rows), "eligible": int(baseline.count()),
            "baseline_flags": int(baseline.sum()), "scenario_flags": int(scenario.sum()),
            "added": int((scenario & ~baseline).sum()), "removed": int((baseline & ~scenario).sum())}

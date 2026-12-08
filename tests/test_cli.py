import subprocess
import sys
from pathlib import Path

import pandas as pd


def test_all_applies_scenario_options(tmp_path):
    output = tmp_path / "custom.csv"
    subprocess.run([sys.executable, "main.py", "all", "--data-dir", str(tmp_path),
                    "--as-of", "2025-11-30", "--safety-stock", "7", "--lead-multiplier", "1.5",
                    "--output", str(output)], cwd=Path(__file__).resolve().parents[1], check=True)
    rows = pd.read_csv(output)
    assert len(rows) == 300
    assert rows.snapshot_date.eq("2025-11-30").all()
    assert rows.scenario_safety_stock.eq(7).all()
    assert rows.scenario_lead_multiplier.eq(1.5).all()

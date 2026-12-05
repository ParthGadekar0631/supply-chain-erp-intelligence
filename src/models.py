"""Build a standalone DuckDB database from the validated source CSVs."""
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from src.validation import KEYS, validate

SQL = Path(__file__).resolve().parents[1] / "sql"
MARTS = {"mart_fulfillment": "sales_line", "mart_supplier": "purchase_line",
         "mart_procurement_cycle": "purchase_line", "mart_inventory": "inventory_daily"}


def build(raw: Path, target: Path) -> dict:
    quality = validate(raw)
    target.parent.mkdir(parents=True, exist_ok=True)
    counts = {}
    with TemporaryDirectory(dir=target.parent) as temporary:
        candidate = Path(temporary) / "model.duckdb"
        with duckdb.connect(str(candidate)) as db:
            db.execute("SET TimeZone='UTC'")
            for table in KEYS:
                db.read_csv(str(raw / f"{table}.csv"), header=True, all_varchar=True).create_view(
                    f"raw_{table}")
            db.execute((SQL / "staging.sql").read_text(encoding="utf-8"))
            for table in KEYS:
                db.execute(f"DROP VIEW raw_{table}")
            db.execute((SQL / "marts.sql").read_text(encoding="utf-8"))
            db.execute((SQL / "inventory.sql").read_text(encoding="utf-8"))
            for mart, source in MARTS.items():
                keys = ", ".join(KEYS[source])
                rows, unique = db.execute(
                    f"SELECT count(*), count(DISTINCT ({keys})) FROM {mart}").fetchone()
                if rows != unique or rows != quality["rows"][source]:
                    raise ValueError(f"{mart}: grain mismatch ({rows} rows, {unique} keys)")
                counts[mart] = rows
        candidate.replace(target)
    return {"database": str(target), "rows": counts}

# Enterprise Supply Chain & ERP Intelligence

A fictional distributor needs to explain missed deliveries and decide which products to replenish across three warehouses. This independent portfolio project will connect purchase, sales and inventory records in a read-only analytical model.

**Current milestone:** Day 3 SQL marts built and reconciled. Follow the [delivery log](docs/progress.md) for tested commands and results.

The planned pipeline generates synthetic CSVs with Python and pandas, validates daily inventory movements, and builds DuckDB marts. A four-page Streamlit and Plotly dashboard will read those marts and export filtered exceptions. A business analysis case study will trace the proposed purchasing workflow to acceptance tests.

- [Project charter and requirements](docs/BRD.md)
- [Business questions and KPI definitions](docs/kpis.md)
- [Source data contract](docs/data_dictionary.md)
- [Modeling decisions](docs/decisions.md)

## Reproduce the source data

Use Python 3.11. On Windows, create the environment with `py -3.11 -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`. On macOS or Linux use `python3.11 -m venv .venv` and `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python main.py generate --seed 42
python main.py validate --seed 42
python -m pytest -q
```

Generation checks all eight CSVs before publishing them to `data/raw/seed-42/`. Repeating the command verifies the existing files against a fresh generation. Use `--data-dir` to build in a separate location. The [reference validation report](outputs/seed42_validation.json) includes row counts, balance totals and file hashes.

## Build the analytical model

Run `python main.py build --seed 42` after generating the sources. This validates the CSVs, stages typed tables, creates a daily calendar, and checks each mart against its source row count and distinct keys before replacing `data/models/seed-42.duckdb`.

The four marts cover fulfillment, supplier receipts, daily inventory and procurement cycles. The line and process views default to December 31, 2025. Use the date-parameterized SQL functions to reconstruct what was observable on an earlier day. For example, this returns OTIF for November commitments at W1 as of November 30.

```sql
SELECT rate_pct(countif(otif), count(otif)) AS otif_pct,
       countif(open_overdue) AS open_overdue_lines
FROM fulfillment_at(DATE '2025-11-30')
WHERE warehouse_id = 'W1' AND promise_month = DATE '2025-11-01';
```

The [reconciliation sample](outputs/day3_reconciliation.csv) includes each numerator, denominator and overdue count. The reference test independently counts eligible CSV records for both reporting periods.

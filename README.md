# Enterprise Supply Chain & ERP Intelligence

A fictional distributor needs to explain missed deliveries and decide which products to replenish across three warehouses. This independent portfolio project will connect purchase, sales and inventory records in a read-only analytical model.

**Current milestone:** Day 2 seeded source data generated and reconciled. Follow the [delivery log](docs/progress.md) for tested commands and results.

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

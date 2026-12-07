# Enterprise Supply Chain & ERP Intelligence

A fictional distributor needs to explain missed deliveries and decide which products to replenish across three warehouses. This independent portfolio project connects purchase, sales and inventory records in a read-only analytical model.

**Current milestone:** Released MVP v1.0.0. Follow the [delivery log](docs/progress.md) for tested commands and results.

The pipeline generates synthetic CSVs with Python and pandas, validates daily inventory movements, and builds DuckDB marts. A four-page Streamlit and Plotly dashboard reads those marts and exports filtered exceptions. A business analysis case study traces the proposed purchasing workflow to acceptance tests.

- [Project charter and requirements](docs/BRD.md)
- [Business questions and KPI definitions](docs/kpis.md)
- [Source data contract](docs/data_dictionary.md)
- [Modeling decisions](docs/decisions.md)

## Release evidence

![November W1 service and inventory dashboard](outputs/screenshots/overview.png)

In November, W1 fulfilled 122 of 248 completed lines on time and in full. Its 67 open overdue lines form a separate follow-up queue. At year-end, increasing safety stock from 10 to 20 units flagged 15 additional SKU/warehouse positions across the network.

- [Executive brief](docs/executive_brief.md) and [three operational findings](docs/findings.md)
- [Two-and-a-half-minute demo](docs/demo.md) and [one-page business case](docs/business_case.md)
- [Release test results](outputs/test_summary.md), [requirements traceability](docs/RTM.csv) and [acceptance cases](docs/UAT.md)

All records are synthetic. The dashboard is read-only. Scenario flags estimate review workload; savings and service improvements require a pilot. Human portfolio review remains pending.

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

## Compare replenishment assumptions

After building the model, run the following from the repository root.

```sh
python main.py scenario --seed 42 --as-of 2025-12-31 --safety-stock 20 --lead-multiplier 1.0
```

The command exports all SKU/warehouse positions for the selected date to `data/exports/seed-42-scenario.csv`. Use `--output` to choose a different CSV. The baseline uses 10 safety-stock units and mean lead days per received line for the preferred supplier through the snapshot date, falling back to the supplier default. A multiplier of 1.5 models lead times 50% longer; safety stock is an absolute unit count. The scenario keeps observed demand and inventory fixed.

In the [December 31 sample](outputs/day4_scenario.csv), increasing safety stock from 10 to 20 units adds 15 reorder recommendations across 300 positions. The first 30 snapshot dates have insufficient demand history and blank reorder flags. A full window with zero demand has blank days of supply and a reorder point equal to safety stock.

## Run the dashboard

From the active Python environment, run `python main.py all --seed 42` to generate, validate, build and export the reference scenario. Then launch the dashboard with `streamlit run app.py`. Use the sidebar to choose the reporting month, warehouse and product category. Supplier selection applies on the two purchasing pages. Each detail table has a CSV download.

| Page | Decision |
|---|---|
| Executive overview | Inspect daily stockouts and drill into late, short or overdue sales lines. |
| Supplier scorecard | Compare receipt lead times, on-time performance and purchasing exceptions. |
| Inventory & reorder | Change safety stock or lead time and inspect baseline and alternative flags side by side. |
| Procurement process | Trace approval and receipt times for the selected request cohort. |

See the [functional requirements](docs/FRD.md), [workflow maps](docs/process_maps.md) and [dashboard screenshots](outputs/screenshots/).

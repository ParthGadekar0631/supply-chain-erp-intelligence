# Enterprise Supply Chain & ERP Intelligence

A fictional distributor needs to explain missed deliveries and decide which products to replenish across three warehouses. This independent portfolio project will connect purchase, sales and inventory records in a read-only analytical model.

**Current milestone:** Day 1 scope and data contracts. Implementation starts on Day 2. Follow the [delivery log](docs/progress.md) for tested commands and results.

The planned pipeline generates synthetic CSVs with Python and pandas, validates daily inventory movements, and builds DuckDB marts. A four-page Streamlit and Plotly dashboard will read those marts and export filtered exceptions. A business analysis case study will trace the proposed purchasing workflow to acceptance tests.

- [Project charter and requirements](docs/BRD.md)
- [Business questions and KPI definitions](docs/kpis.md)
- [Source data contract](docs/data_dictionary.md)
- [Modeling decisions](docs/decisions.md)

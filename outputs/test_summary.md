# MVP release verification

Executed December 6, 2026 on Windows with CPython 3.11.6. Cloned the private GitHub remote into a new directory and used a separate virtual environment installed from requirements.txt. The acceptance run used DuckDB 1.4.4, pandas 2.2.3, pytest 8.3.4, Streamlit 1.50.0 and Plotly 6.3.0.

| Check | Actual result |
|---|---|
| Fresh clone, python main.py all --seed 42 | Exit 0. Published eight validated CSVs, four marts and a 300-position scenario export. Each mart preserved the distinct source keys. |
| python -m pytest -q | 12 passed in 11.25 seconds in the fresh clone. Includes dashboard fixture, source corruption, cutoff rules, inventory windows, scenario sensitivity and independent seeded reconciliation. |
| Second build into a separate empty data directory | Exit 0. The validation reports and all eight SHA-256 source digests matched the first run and the committed seed-42 report. |
| Scenario byte comparison | Two independently generated CSVs were byte-identical. SHA-256 9ecedce776c9948e5f6931afc5837ed6ab5cf22f9d5e69823f66e2b1963c4077. Contents also matched the committed sample after checkout line-ending normalization. |
| W1 November reconciliation | Source snapshots yield 791 zero-stock observations of 3,000 (26.37%) and closing value $260,107.85 (dashboard rounds to $260,108). Fulfillment reconciliation gives 122/248 OTIF and 67 open overdue. |
| Interactive browser | Exercised all four pages and date, warehouse, category and supplier filters. Downloaded the 193 November W1 exceptions and checked their ordered IDs against an independent sales query. Captured four rendered screenshots. |
| Workflow acceptance | Document walkthrough passed rejection and overdue-receipt cases. No transactional approval or real user sign-off was tested. |

[Requirements traceability](../docs/RTM.csv) · [Acceptance details](../docs/UAT.md) · [Synthetic source report](seed42_validation.json)

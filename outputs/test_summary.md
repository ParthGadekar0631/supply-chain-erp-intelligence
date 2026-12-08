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

## December 8 final release diagnostics — v1.0.1

A fresh GitHub clone at dbfdc04 used an isolated Python 3.11 environment installed from requirements.txt. All 42 installed packages passed the dependency check. Two separate invocations of `python main.py all --seed 42` reproduced the release validation report, all eight input digests and the scenario CSV. The complete suite reported **14 passed in 32.55 seconds**.

- Compared sales and supplier eligibility, successes and overdue counts against independent raw-CSV calculations for all 36 warehouse/month combinations. Zero differences. Stockout day counts, observation counts and final-date dollar valuations also matched for every combination.
- Recomputed all three findings exports. Every row matched. All 109,500 inventory rows passed their three balance checks. Across 300 year-end positions, the alternative safety stock added 15 flags and cleared zero.
- A Chromium session exercised the four dashboard pages, global filters, supplier selection, inventory list and CSV download. All 193 downloaded November W1 fulfillment exception IDs matched independent SQL in order.
- Checked local links in README, docs and outputs Markdown files. The RTM, UAT, workflows, business case, executive brief, demo and screenshots are available for human review.
- Corrected two parameter edge cases exposed during diagnostics. The full build now forwards the chosen scenario date, safety stock, lead multiplier and output path. Validation now accepts a valid all-open purchase cohort with zero receipt events. Each fix has a regression test.

The release demonstrates a read-only synthetic portfolio project. Formal scope approval and the PDF's personal review before resume use remain with the reviewer.

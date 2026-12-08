# Delivery log

| Day | Date (Eastern) | Planned hours | Exit deliverable |
|---|---|---:|---|
| 1 | Dec 2 | 2 | Charter, six questions, KPI glossary, stakeholder map, scope checklist and data contract |
| 2 | Dec 3 | 2 | Seeded CSVs, inventory balance check, data dictionary and quality report |
| 3 | Dec 4 | 2 | Typed staging, four marts, eligibility tests and sample reconciliation |
| 4 | Dec 5 | 2 | Inventory windows, scenario comparisons and SQL tests |
| 5 | Dec 6 | 5 | Four dashboard pages, filters, export, screenshots, process maps and FRD |
| 6 | Dec 7 | 5 | Fixture tests, UAT, RTM, three findings and business case |
| 7 | Dec 8 | 4 | Clean-clone run, executive brief, demo script, release tag and portfolio evidence |

## Day 1

Reviewed all eight specification pages. Wrote BRD v0.1, metric definitions, source contracts and decision log. The scope checklist is ready for human review. No stakeholder approval is claimed. Application tests begin with implementation.

**Review:** Check that SC-01 through SC-06 cover the intended decisions. Review the partial-line treatment, supplier lead-time fallback and preceding-30-day window. Next checkpoint generates the data and verifies stock conservation before SQL modeling.

Verification: PowerShell Select-String matched six requirement rows and six business questions. git check-ignore confirmed the source PDF is excluded.

## Day 2 — December 3

Implemented generation and independent CSV validation in src/generation.py and src/validation.py, with the CLI in main.py. Ran generate twice with seed 42 under Python 3.11.6. All eight file hashes matched. The validate command independently reconstructed on-hand, on-order and backorder for all 109,500 SKU/warehouse/dates. Opening 11,939 + receipts 47,656 - shipments 39,287 = closing 20,308 units.

Ran python -m pytest -q against a hand-authored case with short closures and open lines. Four tests passed, including detection of an intermediate one-unit error in each balance measure. Counts and SHA-256 digests are in outputs/seed42_validation.json. Generated inputs remain local.

**Review:** Check closing units against opening, receipts and shipments in the report. Inspect how a short receipt closes the full open purchase commitment in the fixture. No technical blocker. Next checkpoint builds typed DuckDB staging and marts and reconciles open and completed lines.

## Day 3 — December 4

Built typed staging tables, a 365-day calendar and four DuckDB marts. Each sales or purchase view exposes one row per line, and procurement stages are aggregated before joining purchase attributes. Historical cutoff functions hide subsequent receipts and deliveries. The inventory mart exposes closing value, position and stockout flags at daily grain. Rolling demand and scenario controls are scheduled for Day 4.

Ran `python main.py build --seed 42`. Source counts and distinct keys reconciled for 8,000 fulfillment rows, 1,500 supplier rows, 1,500 procurement cycles and 109,500 daily inventory rows. Ran `python -m pytest -q` with Python 3.11.6 and DuckDB 1.4.4. All eight tests passed after normalizing the hand-authored fixture line endings. Tests cover early, exact, late, partial, open and due-today cases, historical visibility and empty denominators.

**Review:** Open outputs/day3_reconciliation.csv. For November commitments at W1, divide 122 OTIF lines by 248 completed lines (49.19%) and nine on-time receipts by 36 received lines (25%). Check that the 67 overdue sales lines and one overdue PO line are reported separately. The CSV-based test also reconciles the full year across all warehouses. Next checkpoint implements the preceding-30-day inventory window, days of supply and scenario comparisons.

## Day 4 — December 5

Implemented the inventory risk mart and parameterized scenario in sql/inventory.sql and the CSV export in src/scenario.py. A trailing calendar window includes zero-order days and excludes the snapshot day. Supplier lead history is weighted per received line and includes receipts through the snapshot date. Excess units above 60 days of positive demand and zero-demand stock are available separately.

Ran `python main.py build --seed 42` and `python main.py scenario --output outputs/day4_scenario.csv`. On December 31, the baseline flagged 99 of 300 eligible positions. Raising safety stock from 10 to 20 units at the observed lead time flagged 114, adding 15 and removing zero. An independent pandas calculation using raw sales, purchases, product assignments and closing snapshots matched both flags on all 300 positions. These are planning recommendations in synthetic data.

Ran `python -m pytest -q`: 11 passed. Inventory tests cover the 30-day boundary, same-day exclusion, incomplete history, zero demand, same-day supplier receipts, default lead time, equality at the reorder threshold and scenario parameter changes.

**Review:** Open outputs/day4_scenario.csv and filter product P005 at warehouse W3. Its inventory position is 28 units; the baseline reorder point is 18.16 and the alternative is 28.16. Verify the flag changes when the threshold crosses the position. Next checkpoint builds the four dashboard pages, filtered export, process maps and FRD.

## Day 5 — December 6

Delivered the four-page Streamlit dashboard, filtered CSV downloads, AS-IS and TO-BE maps and functional requirements. Ran `python main.py all --seed 42` and `python -m pytest -q` (12 passed). The January fixture matched all four overview metrics. A Chromium session exercised the global and supplier filters, switched the inventory list to 100 W1 positions, and captured four screenshots. November W1 displayed 49.19% OTIF and 67 overdue sales lines. The downloaded fulfillment CSV contained all 193 displayed exceptions and its ordered IDs matched an independent sales query.

**Review:** Select November 2025 and W1, download the overview exceptions and trace a PO from the supplier scorecard to procurement. Review the proposed rejection and short-receipt branches. The user requested the remaining validation and release checkpoints on December 6.

## Day 6 — completed early December 6

Ran the acceptance cases in docs/UAT.md and traced all six requirements in docs/RTM.csv. Reviewed rejection and delayed-receipt branches as design walkthroughs. Delivered the impact/effort backlog and one-page business case. sql/findings.sql and three small CSVs quantify W1 stockout exposure, supplier delays and excess stock. Independent raw CSV calculations matched all six warehouse-month counts, twelve supplier summaries and three category excess-value totals. The year-end scenario export matched the committed reference file.

**Review:** Confirm the proposed buyer and approver responsibilities, reproduce one finding and inspect its source records. Stakeholder sign-off remains pending. Next checkpoint is release verification from a new GitHub clone.

## Day 7 — released early December 6

Verified the code from a new GitHub checkout with a separate environment installed from requirements.txt. Two independent seed-42 builds produced identical source digests and scenario CSVs. All 12 pytest cases passed. Verified W1 November closing value independently at $260,107.85. Published the release evidence, executive brief and timed demo. The accelerated schedule was requested by the user. Operational findings describe synthetic data, and process approval was evaluated by walkthrough.

**Human portfolio review:** Open the dashboard, inspect two records behind each major KPI, reproduce one measure and review all six requirements before using the project on a resume. No human approval has been recorded.

## December 7 — PDF plan audit and scheduled Day 6 rerun

Reviewed release v1.0.0 (b072c38) against the seven exit deliverables on page 6, six acceptance requirements on page 5 and release checklist on page 8.

| PDF checkpoint | Evidence and disposition |
|---|---|
| 1. Scope and requirements | BRD, KPI glossary, stakeholder roles and data contract present. The BRD records formal scope and owner approval as pending human review. |
| 2. Data generation | Seed 42 rebuilt into data/audit-dec07. Eight source hashes and the full validation report matched the release reference. All 109,500 daily balances reconciled for each measure. |
| 3. SQL marts | Four marts rebuilt with distinct keys and source counts. Cutoff and fulfillment reconciliation tests passed. |
| 4. Inventory scenario | All 300 year-end positions matched the reference CSV. Raising safety stock from 10 to 20 at lead multiplier 1.0 added 15 flags (99 to 114), with zero removed. |
| 5. Dashboard and workflows | Exercised all four pages and filters in Chromium. November W1 showed 49.19% OTIF and 67 open overdue lines. Downloaded all 193 displayed exceptions and matched their IDs and order to independent sales SQL. BRD, FRD, both maps and four screenshots present. |
| 6. Validation and BA pack | Re-executed the fixture, dashboard, model and seeded reconciliation suite, examined the ten UAT cases and checked the six RTM rows. Re-ran all three findings queries against today's rebuild. All rows matched the published CSVs. Business case and impact/effort matrix present. |
| 7. Release and portfolio | Verified published GitHub release and tag v1.0.0. The December 6 fresh-clone evidence, executive brief, demo and portfolio evidence are in the repository. The PDF's personal review gate remains open. |

**Today's commands and results.** `python main.py all --seed 42 --data-dir data/audit-dec07`, `python main.py validate --seed 42 --data-dir data/audit-dec07` and `python -m pytest -q` succeeded. All 12 tests passed in 9.54 seconds. U01, U03, U04, U06 and U09 have fixture evidence. U02 was repeated in the browser. U05 and U10 matched the released seed-42 baseline. For U07, tracing the proposed rejection branch ended at logged closure before PO issuance. For U08, PO00583 was open on its November 5 promise date, overdue on November 6 and closed seven days late on November 12.

**Decision evidence.** W1 had 791 stockout days out of 3,000 in November (26.37%). V03 had 122 late receipts among 122 received commitments, plus two open overdue. At year-end 52 Parts positions had $250,065.97 in excess stock at standard cost under the 60-day proxy. These are synthetic observations. The business case proposes a pilot to measure service and financial outcomes.

**Human review:** Review scope and assumed owners in the BRD. Before resume use, inspect two source records per important KPI, reproduce one metric independently, and review all six requirements and their evidence.

## December 8 — final release checkpoint

Completed the PDF Day 7 checklist and published patch v1.0.1. The full-build scenario controls and all-open receipt validation each received a regression fix. A new GitHub clone passed 14 tests, two deterministic builds, independent reconciliations across 36 warehouse-months and the three findings checks. Browser navigation and the filtered download also passed. See [final diagnostics](../outputs/test_summary.md). Human scope and portfolio sign-off remain open.

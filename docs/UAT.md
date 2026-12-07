# Acceptance results

Executed by the implementation agent on December 6. Walkthroughs assess the proposed process. Business stakeholder sign-off remains pending.

| Case | Preconditions and input | Expected | Actual result | Status |
|---|---|---|---|---|
| U01 / SC-01 | Hand-authored January fixture, W1, Tools. One short shipment, one zero-stock day and closing stock of five units at $5. | OTIF 0%, overdue 0, stockout 1/31 and value $25. | AppTest displayed 0.00, 0, 3.23 and 25. Exception row SO1 was visible. | Pass |
| U02 / SC-01,06 | Browser with seed 42, November, W1, all categories. Download overview exceptions. | Match source-line logic and displayed count and order. | 49.19% OTIF, 67 overdue. All 193 CSV IDs matched the independent sales query in display order. | Pass |
| U03 / SC-02 | Receipt fixture with early, exact short, late and open lines. | Early and exact count on time, late fails, open excluded. | Lead variances -1, 0 and +2 days on closed lines. Open PO2 has null variance and is overdue at year-end. | Pass |
| U04 / SC-03 | January 31 fixture with 60 units in the preceding 30 days, five units on hand and lead two days. Also query incomplete and zero-demand windows. | Demand 2/day, cover 2.5 days, point 14. Blank cover with missing history or zero demand. | SQL returned the expected values and nulls. Today's 90 units were excluded. | Pass |
| U05 / SC-04 | December 31 seed 42, increase safety stock 10 to 20 with multiplier 1.0. | Existing flags persist. | All 99 baseline flags persisted, 15 added, 114 total. | Pass |
| U06 / SC-04 | Pass negative safety stock, negative lead multiplier or NaN to scenario exporter. | Reject invalid settings and preserve preceding output. | Fixture test raised ValueError for each and verified identical prior bytes. | Pass |
| U07 / SC-05 | Trace a rejected request in the proposed TO-BE map. Approver finds insufficient authorization. | Reason recorded, request closed and no PO issued. | Rejection branch ends at reason and closure. Only the approved branch reaches the buyer. | Pass, design walkthrough |
| U08 / SC-05,02 | Trace a missing receipt past the promise date and inspect a completed late line. | Buyer owns overdue follow-up. Actual receipt closes the line and preserves variance. | TO-BE assigns overdue exception to buyer. PO00583 closed seven days late. SQL fixture treats due-today as open until overdue. | Pass, walkthrough and SQL |
| U09 / SC-06 | Inject a one-unit error into an intermediate daily balance in three separate fixtures. | Fail validation for each affected measure. | Each on-hand, on-order and backorder corruption raised the expected mismatch. | Pass |
| U10 / SC-06 | Regenerate seed 42 and compare source digests and the year-end scenario. | Identical source files and scenario CSV. | See release verification in outputs/test_summary.md. | Pass |

**Human review checklist.** Review two underlying lines per important KPI, reproduce one metric independently, and confirm requirement ownership and proposed controls. Only the reviewer can sign off on portfolio or resume use.

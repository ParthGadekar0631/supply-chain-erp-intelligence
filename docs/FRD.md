# Functional requirements

The portfolio dashboard supports monthly decisions for the synthetic distributor. Roles and control targets below are proposed assumptions for review.

| ID | Screen or control | Behavior and review evidence |
|---|---|---|
| SC-01 | Executive overview | Select a calendar month, warehouse and category. OTIF uses completed sales lines promised in the month and visible by month-end. Open overdue lines have a promise strictly before cutoff. Stockout rate uses daily observations in the month. Closing USD value uses only the final snapshot. Drill into failed deliveries and overdue lines by order ID. |
| SC-02 | Supplier scorecard | Filter by supplier within the purchase cohort. Compare mean completed lead time and on-time rate. A partial receipt closes a PO line and is separately flagged. A missing receipt is open; once past promise it enters the exception list. |
| SC-03 | Inventory and reorder | Display one position per product and warehouse at month-end. Show days of supply and excess units from the inventory mart. A zero-demand position has blank days of supply. Incomplete 30-day windows have blank flags. Select all positions to inspect these rows. |
| SC-04 | Scenario controls | Accept nonnegative safety-stock units and a nonnegative lead-time multiplier. Show baseline and scenario flags side by side for the same position. Equality triggers reorder. No order is issued by a scenario. |
| SC-05 | Procurement process | Group by request month. Expose timestamps and elapsed approval hours and receipt days only when the closing stage exists. Apply the proposed approval and exception rules below during walkthrough UAT. |
| SC-06 | Filtered downloads | Each CSV contains the displayed detail frame in the same column and row order, with headers even for zero matches. Inputs are local validated marts. An empty denominator displays a dash. |

## Proposed procurement controls

1. The requester records item, warehouse, positive quantity, need date and business reason. Return incomplete requests for correction before approval.
2. A designated approver checks need, available budget and quantity. Record the reviewer, decision, reason and timestamp. The buyer may issue a PO only after approval. Rejection closes the request; revision requires a new review.
3. The buyer records the supplier promise at issue and owns follow-up when the promise has passed and no receipt exists. Receiving records actual units and receipt time. A short receipt closes the modeled line and opens a discrepancy for buyer review.
4. Proposed measures for a future pilot are the share of issued POs with prior approval (target 100%) and overdue exceptions with a named buyer and next action (target 100%). The synthetic log contains issued POs. Rejected requests, budgets, reviewer identities and exception follow-up are walkthrough cases for the proposed process.

See [workflow maps](process_maps.md) for handoffs and [KPI definitions](kpis.md) for population and cutoff rules.

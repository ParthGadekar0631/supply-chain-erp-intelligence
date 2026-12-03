# Modeling and delivery decisions

- Use the complete 2025 calendar year for the synthetic dataset. Seed 42 is the reference build. Treat business dates as UTC and evaluate overdue status at the selected cutoff, strictly after the promise date.
- A dated delivery or receipt closes the line, including a terminal short delivery or receipt. Outstanding open quantities remain in backlog or on order until closure. Reconstruct history using only events available by the cutoff.
- Assign a preferred supplier per product. For reorder calculations use that supplier's average completed order-to-receipt days through the snapshot date, with its documented default when no receipt history exists. Baseline safety stock is 10 units. Scenario controls change only lead time and safety stock. Flag changes are planning outputs.
- Use promise date for fulfillment and supplier commitment cohorts. Use snapshot date for inventory and request date for procurement cycles. Apply the warehouse and product category filters at their fact grain. Limit supplier filtering to purchase-based views.
- Start on Wednesday, December 2. Preserve checkpoint sequence and the 2/2/2/2/5/5/4 hour planning allowances. Target release Tuesday, December 8. These allowances describe planned effort.
- The private repository stores project artifacts. The original specification is available locally under the ignored reference directory. Human approval and portfolio review remain attributable only to an actual reviewer.

## Synthetic scenario assumptions

Sales order dates are weighted toward the final quarter. Supplier V03 has four additional simulated transit days. Receipts enter stock before daily shipments. Eligible sales lines wait in readiness order until stock is available, then close on the first shipment. Short receipts and deliveries close the outstanding commitment. There are no inventory adjustments, transfers or pre-year open orders. These are generation assumptions for later analysis.

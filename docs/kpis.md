# Business questions and KPI contract

| ID | Decision question | Output |
|---|---|---|
| Q1 | Where does fulfillment fail? | Group sales lines by warehouse, product and promise month. Drill into late and partial deliveries. |
| Q2 | Which suppliers miss commitments? | Compare receipt with promise and list open overdue purchase lines separately. |
| Q3 | Where is capital tied up? | Closing value, days of supply and excess stock by product and warehouse. |
| Q4 | What should be replenished? | Baseline and scenario reorder flags with the assumptions used. |
| Q5 | Where does procurement stall? | Request-to-approval and order-to-receipt durations with exception records. |
| Q6 | What should management do first? | Rank interventions using service risk, demand volume and inventory value. |

| Measure | Contract |
|---|---|
| OTIF | Completed sales lines delivered on/before promise and in full divided by eligible completed lines. A terminal partial delivery enters the denominator and fails OTIF. Show open overdue lines separately. |
| Stockout rate | Observed active SKU/warehouse days with zero closing on-hand divided by all observed active SKU/warehouse days in the interval. |
| Supplier on-time | Received PO lines with receipt on/before promise divided by received lines. Show short receipts separately. |
| Closing inventory value | Sum closing on-hand times standard unit cost across eligible products and warehouses on the selected final date. |
| Days of supply | Closing on-hand divided by mean daily ordered demand over the previous 30 calendar days, excluding the snapshot date. Include zero-order days. Return null for zero demand or incomplete history. |
| Reorder point | Mean daily demand times mean supplier lead days plus safety-stock units. Flag when on-hand plus on-order minus backorder is at or below this point. |
| Excess stock | Planning proxy at period end: units above 60 days of trailing demand, floored at zero. Report zero-demand inventory separately. |

Aggregate rates from counts. An empty denominator yields null. Compute inventory windows before applying the dashboard date filter.

# Operational findings

All figures describe the seed-42 distributor. Three queries in [findings.sql](../sql/findings.sql) reproduce the evidence. Independent calculations used daily stock, purchase lines, sales quantities and standard costs from the raw CSVs.

| Observation | Decision and owner |
|---|---|
| W1 had the highest November stockout exposure. Its zero-stock days rose from 687 of 3,100 SKU-days in October (22.16%) to 791 of 3,000 in November (26.37%), up 4.21 percentage points. W2 reached 22.30% and W3 reached 19.93%. | Warehouse supervisor should review W1's zero-stock positions alongside overdue demand. Use the November overview to inspect the 67 open overdue sales lines. Zero stock alone does not establish the cause of an individual late order. |
| V03 missed promise on all 122 received lines promised in 2025. Two further lines were still open overdue at year-end. For example, W1 PO00583 was promised November 5 and received November 12. | Procurement lead should review V03 promise assumptions and agree follow-up on open exceptions. The synthetic generator gives V03 additional transit time. |
| At December close, 52 of 102 Parts positions held stock above 60 days of trailing positive demand. Their excess proxy at standard cost was $250,065.97, compared with $169,840.92 for Supplies and $143,049.65 for Tools. Parts also held 168 units at positions with zero trailing demand, evaluated separately. | Finance and replenishment leads should review Parts purchase commitments against expected demand before changing orders. Standard-cost exposure is a prioritization measure. |

[Stockout counts](../outputs/stockouts.csv) · [Supplier receipts](../outputs/supplier_delays.csv) · [Excess inventory](../outputs/excess_stock.csv)

## Scenario sensitivity

At December 31, 99 of 300 positions met the baseline threshold. Raising safety stock from 10 to 20 units while holding lead days and demand fixed triggered 15 additional flags and cleared zero. P005 at W3 had position 28 and points of 18.16 and 28.16. The simulation measures decision changes. Purchase quantities, subsequent service and cash impact require a separate pilot. [Scenario output](../outputs/day4_scenario.csv)

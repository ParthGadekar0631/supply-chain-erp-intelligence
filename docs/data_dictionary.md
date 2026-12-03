# Source data contract

Use ISO dates, UTC event timestamps, integer unit counts and USD unit costs. IDs are stable, non-null keys. Counts below are generation targets; Day 2 will record actual counts.

| Entity | Grain and target | Fields and validation |
|---|---|---|
| dim_product | One product_id, 100 | category, standard_cost (positive), active_from. |
| dim_supplier | One supplier_id, 12 | name, default_lead_days (positive). |
| dim_warehouse | One warehouse_id, 3 | region. |
| purchase_line | One po_line_id, about 1,500 | supplier_id, product_id, warehouse_id, ordered_qty, order_date, promised_date, receipt_date, received_qty. |
| sales_line | One order_line_id, about 8,000 | product_id, warehouse_id, order_date, promised_date, delivered_date, ordered_qty, delivered_qty. |
| inventory_daily | One snapshot_date/product_id/warehouse_id, 109,500 if all active throughout 2025 | on_hand_qty, on_order_qty, backorder_qty at close. Require one record per active pair per date. |
| procurement_event | One event_id per stage occurrence | po_line_id, stage, event_ts, actor_role. Requested, approved and ordered for issued POs, received for closed receipts. |

All foreign keys must resolve. Reject duplicate keys, negative quantities, orders with zero quantity, actual quantities above ordered quantities, promises before order, invalid event chronology and deliveries/receipts before order. Missing actual date means open and requires zero actual quantity. A closed short line requires a positive actual quantity. Opening inventory plus dated receipts minus shipments must equal closing on-hand at each grain. Store opening balances explicitly. Never join sales and procurement facts directly on product to compute a rate.

Build a daily calendar and four SQL marts. Preserve one sales line in mart_fulfillment, one purchase line in mart_supplier and mart_procurement_cycle, and one product/warehouse/day in mart_inventory. Aggregate events to stages before joining purchase lines.

## Seed 42 actual counts

| Source | Rows |
|---|---:|
| dim_product | 100 |
| dim_supplier | 12 |
| dim_warehouse | 3 |
| opening_inventory | 300 |
| purchase_line | 1,500 |
| sales_line | 8,000 |
| procurement_event | 5,956 |
| inventory_daily | 109,500 |

Each product has one preferred supplier_id. opening_inventory holds opening_qty per product_id and warehouse_id immediately before January 1. The daily backlog includes all open sales demand from the order date. A terminal short closes the entire commitment and moves only the actual units. On-order quantity uses the same closure rule for purchase lines.

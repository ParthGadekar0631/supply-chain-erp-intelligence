CREATE MACRO fulfillment_at(cutoff) AS TABLE
WITH visible AS (
    SELECT s.* EXCLUDE (delivered_date, delivered_qty), p.category,
           CASE WHEN delivered_date <= cutoff THEN delivered_date END AS delivered_date,
           CASE WHEN delivered_date <= cutoff THEN delivered_qty ELSE 0 END AS delivered_qty
    FROM sales_line s JOIN dim_product p USING (product_id)
    WHERE order_date <= cutoff
)
SELECT *, date_trunc('month', promised_date)::DATE AS promise_month,
       delivered_date IS NOT NULL AS completed,
       CASE WHEN delivered_date IS NOT NULL THEN
           delivered_date <= promised_date AND delivered_qty = ordered_qty END AS otif,
       delivered_date IS NOT NULL AND delivered_qty < ordered_qty AS partial_delivery,
       delivered_date IS NULL AND promised_date < cutoff AS open_overdue
FROM visible;

CREATE MACRO supplier_at(cutoff) AS TABLE
WITH visible AS (
    SELECT l.* EXCLUDE (receipt_date, received_qty), p.category, s.name AS supplier_name,
           CASE WHEN receipt_date <= cutoff THEN receipt_date END AS receipt_date,
           CASE WHEN receipt_date <= cutoff THEN received_qty ELSE 0 END AS received_qty
    FROM purchase_line l JOIN dim_product p USING (product_id)
    JOIN dim_supplier s ON s.supplier_id = l.supplier_id
    WHERE order_date <= cutoff
)
SELECT *, date_trunc('month', promised_date)::DATE AS promise_month,
       receipt_date IS NOT NULL AS received,
       receipt_date <= promised_date AS on_time,
       receipt_date - promised_date AS receipt_variance_days,
       receipt_date - order_date AS lead_days,
       receipt_date IS NOT NULL AND received_qty < ordered_qty AS partial_receipt,
       receipt_date IS NULL AND promised_date < cutoff AS open_overdue
FROM visible;

CREATE MACRO rate_pct(successes, eligible) AS 100.0 * successes / nullif(eligible, 0);

CREATE VIEW mart_fulfillment AS
SELECT * FROM fulfillment_at(DATE '2025-12-31');

CREATE VIEW mart_supplier AS
SELECT * FROM supplier_at(DATE '2025-12-31');

CREATE VIEW mart_inventory AS
SELECT i.*, p.category, p.standard_cost, p.supplier_id,
       on_hand_qty = 0 AS stockout,
       on_hand_qty * standard_cost AS inventory_value,
       on_hand_qty + on_order_qty - backorder_qty AS inventory_position
FROM inventory_daily i JOIN dim_product p USING (product_id);

CREATE MACRO procurement_at(cutoff) AS TABLE
WITH stages AS (
    SELECT po_line_id,
           max(event_ts) FILTER (WHERE stage = 'requested') AS requested_at,
           max(event_ts) FILTER (WHERE stage = 'approved') AS approved_at,
           max(event_ts) FILTER (WHERE stage = 'ordered') AS ordered_at,
           max(event_ts) FILTER (WHERE stage = 'received') AS received_at
    FROM procurement_event
    WHERE event_ts < (cutoff::DATE + INTERVAL 1 DAY) AT TIME ZONE 'UTC'
    GROUP BY po_line_id
)
SELECT s.*, l.product_id, l.warehouse_id, l.supplier_id, p.category,
       epoch(approved_at - requested_at) / 3600 AS approval_hours,
       epoch(received_at - ordered_at) / 86400 AS order_to_receipt_days
FROM stages s JOIN purchase_line l USING (po_line_id)
JOIN dim_product p USING (product_id);

CREATE VIEW mart_procurement_cycle AS
SELECT * FROM procurement_at(DATE '2025-12-31');

CREATE TABLE dim_product AS
SELECT
    product_id,
    category,
    standard_cost::DECIMAL(12,2) AS standard_cost,
    active_from::DATE AS active_from,
    supplier_id
FROM raw_dim_product;

CREATE TABLE dim_supplier AS
SELECT
    supplier_id,
    name,
    default_lead_days::INTEGER AS default_lead_days
FROM raw_dim_supplier;

CREATE TABLE dim_warehouse AS
SELECT
    warehouse_id,
    region
FROM raw_dim_warehouse;

CREATE TABLE opening_inventory AS
SELECT
    product_id,
    warehouse_id,
    opening_qty::INTEGER AS opening_qty
FROM raw_opening_inventory;

CREATE TABLE purchase_line AS
SELECT
    po_line_id,
    product_id,
    warehouse_id,
    supplier_id,
    order_date::DATE AS order_date,
    promised_date::DATE AS promised_date,
    ordered_qty::INTEGER AS ordered_qty,
    receipt_date::DATE AS receipt_date,
    received_qty::INTEGER AS received_qty
FROM raw_purchase_line;

CREATE TABLE sales_line AS
SELECT
    order_line_id,
    product_id,
    warehouse_id,
    order_date::DATE AS order_date,
    promised_date::DATE AS promised_date,
    ordered_qty::INTEGER AS ordered_qty,
    delivered_date::DATE AS delivered_date,
    delivered_qty::INTEGER AS delivered_qty
FROM raw_sales_line;

CREATE TABLE inventory_daily AS
SELECT
    snapshot_date::DATE AS snapshot_date,
    product_id,
    warehouse_id,
    on_hand_qty::INTEGER AS on_hand_qty,
    on_order_qty::INTEGER AS on_order_qty,
    backorder_qty::INTEGER AS backorder_qty
FROM raw_inventory_daily;

CREATE TABLE procurement_event AS
SELECT
    event_id,
    po_line_id,
    stage,
    event_ts::TIMESTAMPTZ AS event_ts,
    actor_role
FROM raw_procurement_event;

CREATE TABLE dim_calendar AS
SELECT day::DATE AS calendar_date, date_trunc('month', day)::DATE AS month_start
FROM generate_series(DATE '2025-01-01', DATE '2025-12-31', INTERVAL 1 DAY) AS dates(day);

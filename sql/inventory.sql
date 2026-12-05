CREATE VIEW mart_inventory AS
WITH daily_demand AS (
    SELECT product_id, warehouse_id, order_date, sum(ordered_qty) AS demand_units
    FROM sales_line GROUP BY product_id, warehouse_id, order_date
), history AS (
    SELECT i.*, count(*) OVER demand_window AS observed_days,
           sum(coalesce(d.demand_units, 0)) OVER demand_window AS trailing_units
    FROM inventory_daily i
    LEFT JOIN daily_demand d ON i.product_id = d.product_id AND i.warehouse_id = d.warehouse_id
                            AND i.snapshot_date = d.order_date
    WINDOW demand_window AS (PARTITION BY i.product_id, i.warehouse_id ORDER BY i.snapshot_date
        RANGE BETWEEN INTERVAL 30 DAY PRECEDING AND INTERVAL 1 DAY PRECEDING)
), receipt_days AS (
    SELECT supplier_id, receipt_date, sum(receipt_date - order_date) AS lead_days,
           count(*) AS receipts
    FROM purchase_line WHERE receipt_date IS NOT NULL GROUP BY supplier_id, receipt_date
), supplier_history AS (
    SELECT supplier_id, receipt_date,
           sum(lead_days) OVER cumulative / sum(receipts) OVER cumulative AS mean_lead_days
    FROM receipt_days
    WINDOW cumulative AS (PARTITION BY supplier_id ORDER BY receipt_date)
), metrics AS (
    SELECT h.*, p.category, p.standard_cost, p.supplier_id,
           h.on_hand_qty = 0 AS stockout, h.on_hand_qty * p.standard_cost AS inventory_value,
           h.on_hand_qty + h.on_order_qty - h.backorder_qty AS inventory_position,
           CASE WHEN observed_days = 30 THEN trailing_units / 30.0 END AS mean_daily_demand,
           coalesce(r.mean_lead_days, s.default_lead_days) AS lead_days,
           r.receipt_date IS NULL AS used_default_lead, 10 AS safety_stock
    FROM history h JOIN dim_product p USING (product_id)
    JOIN dim_supplier s ON s.supplier_id = p.supplier_id
    ASOF LEFT JOIN supplier_history r ON p.supplier_id = r.supplier_id
                                     AND h.snapshot_date >= r.receipt_date
)
SELECT *, on_hand_qty / nullif(mean_daily_demand, 0) AS days_of_supply,
       mean_daily_demand * lead_days + safety_stock AS reorder_point,
       inventory_position <= reorder_point AS reorder_flag,
       CASE WHEN mean_daily_demand > 0 THEN greatest(0, on_hand_qty - mean_daily_demand * 60)
            END AS excess_units,
       CASE WHEN mean_daily_demand = 0 THEN on_hand_qty END AS zero_demand_stock_units
FROM metrics;

CREATE MACRO inventory_scenario(cutoff, safety_units, lead_multiplier) AS TABLE
SELECT *, safety_units AS scenario_safety_stock, lead_multiplier AS scenario_lead_multiplier,
       lead_days * lead_multiplier AS scenario_lead_days,
       mean_daily_demand * scenario_lead_days + safety_units AS scenario_reorder_point,
       inventory_position <= scenario_reorder_point AS scenario_flag
FROM mart_inventory WHERE snapshot_date = cutoff::DATE;

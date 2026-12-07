-- November vs October stockout exposure by warehouse (observed SKU-days).
SELECT warehouse_id, strftime(snapshot_date, '%Y-%m') AS month,
       countif(stockout) AS stockout_days, count(*) AS observed_days,
       round(rate_pct(countif(stockout),count(*)),2) AS stockout_pct
FROM mart_inventory WHERE snapshot_date BETWEEN '2025-10-01' AND '2025-11-30'
GROUP BY ALL ORDER BY warehouse_id, month;

-- Supplier commitments promised during the observation year, as of year-end.
SELECT supplier_id, count(on_time) AS receipts, countif(on_time IS FALSE) AS late,
       round(rate_pct(countif(on_time IS FALSE), count(on_time)),2) AS late_pct,
       countif(open_overdue) AS open_overdue
FROM mart_supplier WHERE promised_date BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY supplier_id ORDER BY late_pct DESC NULLS LAST, supplier_id;

-- Closing positive-demand excess proxy, separately counting zero-demand stock.
SELECT category, count(*) AS positions, countif(excess_units>0) AS excess_positions,
       round(sum(excess_units * standard_cost),2) AS excess_value_usd,
       sum(coalesce(zero_demand_stock_units,0)) AS zero_demand_units
FROM mart_inventory WHERE snapshot_date = '2025-12-31'
GROUP BY category ORDER BY excess_value_usd DESC, category;

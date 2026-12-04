-- Bind cohort start, report cutoff and warehouse. NULL warehouse selects all.
WITH filters AS (
    SELECT $start::DATE AS start_date, $cutoff::DATE AS cutoff, $warehouse::VARCHAR AS warehouse
), sales AS (
    SELECT count(otif) AS completed, countif(otif) AS otif_lines,
           countif(open_overdue) AS overdue_sales
    FROM fulfillment_at($cutoff::DATE), filters
    WHERE promised_date BETWEEN start_date AND cutoff
      AND (warehouse IS NULL OR warehouse_id = warehouse)
), purchases AS (
    SELECT count(on_time) AS received, countif(on_time) AS on_time_receipts,
           countif(open_overdue) AS overdue_purchases
    FROM supplier_at($cutoff::DATE), filters
    WHERE promised_date BETWEEN start_date AND cutoff
      AND (warehouse IS NULL OR warehouse_id = warehouse)
)
SELECT *, rate_pct(otif_lines, completed) AS otif_pct,
       rate_pct(on_time_receipts, received) AS supplier_on_time_pct
FROM sales CROSS JOIN purchases;

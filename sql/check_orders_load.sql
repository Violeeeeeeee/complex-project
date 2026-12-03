-- US-07 acceptance check: last load per source, and reject reasons.
-- PowerShell: Get-Content sql/check_orders_load.sql | docker exec -i gadgetbox-warehouse psql -U gadgetbox -d gadgetbox

SELECT DISTINCT ON (source)
       source, source_file, status, rows_read, rows_loaded, rows_rejected,
       rows_read - rows_rejected = rows_loaded AS counts_match,
       started_at, finished_at
FROM staging.load_log
ORDER BY source, started_at DESC;

SELECT l.source, r.reject_reason, count(*) AS rows
FROM staging.reject_log r
JOIN staging.load_log l USING (batch_id)
WHERE l.batch_id IN (SELECT DISTINCT ON (source) batch_id FROM staging.load_log ORDER BY source, started_at DESC)
GROUP BY l.source, r.reject_reason
ORDER BY l.source, r.reject_reason;

SELECT 'raw_customers' AS table_name, count(*) FROM staging.raw_customers
UNION ALL SELECT 'raw_orders', count(*) FROM staging.raw_orders
UNION ALL SELECT 'raw_order_lines', count(*) FROM staging.raw_order_lines;

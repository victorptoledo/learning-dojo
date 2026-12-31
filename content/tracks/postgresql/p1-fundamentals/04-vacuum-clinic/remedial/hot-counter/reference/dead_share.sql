SELECT relname, round(100.0 * dead / nullif(live + dead, 0), 1) AS dead_percent
FROM table_stats
WHERE 100.0 * dead / nullif(live + dead, 0) > 20
ORDER BY dead_percent DESC, relname;

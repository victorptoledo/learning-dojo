SELECT c.relname AS table_name, count(a.attnum) AS columns
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
LEFT JOIN pg_attribute AS a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
WHERE n.nspname = 'school'
  AND c.relkind = 'r'
GROUP BY c.oid, c.relname
ORDER BY columns DESC, c.relname;

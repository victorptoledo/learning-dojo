SELECT i.relname AS index_name, t.relname AS table_name, pg_relation_size(i.oid) AS bytes
FROM pg_index AS x
JOIN pg_class AS i ON i.oid = x.indexrelid
JOIN pg_class AS t ON t.oid = x.indrelid
JOIN pg_namespace AS n ON n.oid = i.relnamespace
WHERE n.nspname = 'school'
  AND pg_relation_size(i.oid) > 102400
ORDER BY bytes DESC;

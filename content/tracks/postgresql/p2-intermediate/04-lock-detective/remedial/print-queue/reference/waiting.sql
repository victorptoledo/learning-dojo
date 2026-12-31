SELECT application_name, cardinality(pg_blocking_pids(pid)) AS blockers
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0
ORDER BY application_name;

-- Helpers of the on-call tests (no tests here).

CREATE SCHEMA oncall_test;

-- The totals of the fixture's events, saved before any learner file runs.
CREATE TABLE oncall_test.events_before AS
SELECT count(*) AS n, sum(id) AS ids, sum(tenant_id) AS tenants, min(created_at) AS first, max(created_at) AS last
FROM events;

-- How many events each month had, before any learner file runs.
CREATE TABLE oncall_test.month_counts_before AS
SELECT date_trunc('month', created_at) AS month, count(*) AS n FROM events GROUP BY 1;

-- The partitions of a table with their bounds, in bound order (default last).
CREATE FUNCTION oncall_test.partitions(parent regclass)
RETURNS TABLE (name text, bound text) LANGUAGE sql AS $$
    SELECT c.relname::text, pg_get_expr(c.relpartbound, c.oid)
    FROM pg_inherits i JOIN pg_class c ON c.oid = i.inhrelid
    WHERE i.inhparent = parent
    ORDER BY pg_get_expr(c.relpartbound, c.oid) = 'DEFAULT', c.relname
$$;

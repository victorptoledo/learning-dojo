-- Stage 2 contract: retention.sql drops old months whole and logs them; tenant_index.sql indexes every partition.

SELECT dojo.script_eq(
    'drop_partitions_before drops the old months, oldest first',
    'retention.sql',
    $$SELECT array_agg(d) FROM drop_partitions_before('2026-04-01') AS d$$,
    $$VALUES (ARRAY['events_2026_01', 'events_2026_02', 'events_2026_03'])$$,
    setup => $$SELECT dojo.run_file('partitions.sql')$$
);

SELECT dojo.script_eq(
    'the rows of the dropped months are gone and the rest stay',
    'retention.sql',
    $$SELECT (SELECT count(*) FROM dropped),
             count(*) = (SELECT n FROM oncall_test.events_before)
                        - (SELECT sum(n) FROM oncall_test.month_counts_before WHERE month < '2026-03-01'),
             min(created_at) >= '2026-03-01',
             (SELECT string_agg(name, ' ') FROM oncall_test.partitions('events'))
      FROM events$$,
    $$VALUES (2, true, true, 'events_2026_03 events_2026_04 events_2026_05 events_2026_06 events_default')$$,
    setup => $$SELECT dojo.run_file('partitions.sql')$$,
    after => $$CREATE TEMP TABLE dropped AS SELECT * FROM drop_partitions_before('2026-03-01')$$
);

SELECT dojo.script_eq(
    'each drop is logged with its row count',
    'retention.sql',
    $$SELECT partition, rows = expected, dropped_at = now()
      FROM archive_log JOIN oncall_test.month_counts ON month_counts.name = archive_log.partition
      ORDER BY partition$$,
    $$VALUES ('events_2026_01', true, true), ('events_2026_02', true, true)$$,
    setup => $$SELECT dojo.run_file('partitions.sql');
               CREATE TABLE oncall_test.month_counts AS
               SELECT 'events_' || to_char(date_trunc('month', created_at), 'YYYY_MM') AS name, count(*) AS expected
               FROM events GROUP BY 1$$,
    after => $$SELECT count(*) FROM drop_partitions_before('2026-03-01')$$
);

SELECT dojo.script_eq(
    'nothing to drop returns nothing, and the default partition always stays',
    'retention.sql',
    $$SELECT (SELECT count(*) FROM first_call), (SELECT count(*) FROM second_call),
             (SELECT string_agg(name, ' ') FROM oncall_test.partitions('events')),
             (SELECT count(*) FROM archive_log)$$,
    $$VALUES (0, 6, 'events_default', 6)$$,
    setup => $$SELECT dojo.run_file('partitions.sql')$$,
    after => $$CREATE TEMP TABLE first_call AS SELECT * FROM drop_partitions_before('2026-01-01');
               CREATE TEMP TABLE second_call AS SELECT * FROM drop_partitions_before('2030-01-01')$$
);

SELECT dojo.script_fails(
    'the cutoff must be the first day of a month',
    'retention.sql',
    $$SELECT drop_partitions_before('2026-03-15')$$,
    '22023',
    'a cutoff in the middle of a month should raise SQLSTATE 22023',
    setup => $$SELECT dojo.run_file('partitions.sql')$$
);

SELECT dojo.script_eq(
    'the tenant index exists on every partition, also on ones created later',
    'tenant_index.sql',
    $$SELECT count(*) FILTER (WHERE has_index), count(*)
      FROM (SELECT p.name, EXISTS (
                SELECT FROM pg_index x JOIN pg_attribute a ON a.attrelid = x.indrelid AND a.attnum = x.indkey[0]
                WHERE x.indrelid = to_regclass(p.name) AND a.attname = 'tenant_id' AND x.indnatts >= 2) AS has_index
            FROM oncall_test.partitions('events') AS p) AS t$$,
    $$VALUES (8, 8)$$,
    setup => $$SELECT dojo.run_file('partitions.sql')$$,
    after => $$SELECT ensure_partitions('2026-07-01', '2026-07-01')$$
);

SELECT dojo.script_eq(
    'one tenant''s month is read with the index',
    'tenant_index.sql',
    $$SELECT dojo.plan($q$SELECT * FROM events WHERE tenant_id = 42
                         AND created_at >= '2026-05-01' AND created_at < '2026-06-01'$q$) ~ 'Index|Bitmap',
             dojo.plan($q$SELECT * FROM events WHERE tenant_id = 42
                         AND created_at >= '2026-05-01' AND created_at < '2026-06-01'$q$) NOT LIKE '%events_2026_04%'$$,
    $$VALUES (true, true)$$,
    setup => $$SELECT dojo.run_file('partitions.sql')$$,
    after => $$ANALYZE events$$
);

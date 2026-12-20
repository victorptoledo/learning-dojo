-- Stage 1 contract: partitions.sql turns events into monthly partitions without losing a row.

SELECT dojo.script_ok(
    'events is partitioned by range on created_at',
    'partitions.sql',
    $$SELECT p.partstrat = 'r' AND pg_get_partkeydef('events'::regclass) = 'RANGE (created_at)'
      FROM pg_partitioned_table p WHERE p.partrelid = 'events'::regclass$$,
    'events should be PARTITION BY RANGE (created_at)'
);

SELECT dojo.script_eq(
    'one partition per month and a default',
    'partitions.sql',
    $$SELECT name, bound FROM oncall_test.partitions('events')$$,
    $$VALUES
        ('events_2026_01', 'FOR VALUES FROM (''2026-01-01 00:00:00+00'') TO (''2026-02-01 00:00:00+00'')'),
        ('events_2026_02', 'FOR VALUES FROM (''2026-02-01 00:00:00+00'') TO (''2026-03-01 00:00:00+00'')'),
        ('events_2026_03', 'FOR VALUES FROM (''2026-03-01 00:00:00+00'') TO (''2026-04-01 00:00:00+00'')'),
        ('events_2026_04', 'FOR VALUES FROM (''2026-04-01 00:00:00+00'') TO (''2026-05-01 00:00:00+00'')'),
        ('events_2026_05', 'FOR VALUES FROM (''2026-05-01 00:00:00+00'') TO (''2026-06-01 00:00:00+00'')'),
        ('events_2026_06', 'FOR VALUES FROM (''2026-06-01 00:00:00+00'') TO (''2026-07-01 00:00:00+00'')'),
        ('events_default', 'DEFAULT')$$,
    ordered => true
);

SELECT dojo.script_eq(
    'every row is kept, in the right partition',
    'partitions.sql',
    $$SELECT count(*), sum(id), sum(tenant_id), min(created_at), max(created_at),
             (SELECT count(*) FROM events_default),
             (SELECT count(*) FROM events_2026_03) = (SELECT count(*) FROM events
                  WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01')
      FROM events$$,
    $$SELECT n, ids, tenants, first, last, 0, true FROM oncall_test.events_before$$
);

SELECT dojo.script_eq(
    'the primary key includes the partition key, and the old table is gone',
    'partitions.sql',
    $$SELECT pg_get_constraintdef(oid), (SELECT count(*) FROM pg_class WHERE relname = 'events_old')
      FROM pg_constraint WHERE conrelid = 'events'::regclass AND contype = 'p'$$,
    $$VALUES ('PRIMARY KEY (id, created_at)', 0)$$
);

SELECT dojo.script_eq(
    'new events still get the next id',
    'partitions.sql',
    $$INSERT INTO events (tenant_id, kind, created_at) VALUES (1, 'login', '2026-06-30 23:00+00')
      RETURNING id, tableoid::regclass::text$$,
    $$VALUES (240001, 'events_2026_06')$$
);

SELECT dojo.script_eq(
    'a query for one month reads only that partition',
    'partitions.sql',
    $$SELECT dojo.plan($q$SELECT count(*) FROM events
                         WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'$q$) LIKE '%events_2026_03%',
             dojo.plan($q$SELECT count(*) FROM events
                         WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'$q$) NOT LIKE '%events_2026_02%'$$,
    $$VALUES (true, true)$$
);

SELECT dojo.script_eq(
    'ensure_partitions creates the months ahead once',
    'partitions.sql',
    $$SELECT ensure_partitions('2026-06-15', '2026-09-01'), ensure_partitions('2026-07-01', '2026-09-30'),
             (SELECT string_agg(name, ' ' ORDER BY name) FROM oncall_test.partitions('events') WHERE name > 'events_2026_06'
                  AND name <> 'events_default')$$,
    $$VALUES (3, 0, 'events_2026_07 events_2026_08 events_2026_09')$$
);

SELECT dojo.script_eq(
    'rows of a month without a partition land in the default one',
    'partitions.sql',
    $$INSERT INTO events (tenant_id, kind, created_at) VALUES (7, 'view', '2027-01-15+00') RETURNING tableoid::regclass::text$$,
    $$VALUES ('events_default')$$
);

SELECT dojo.script_fails(
    'ensure_partitions refuses an empty range',
    'partitions.sql',
    $$SELECT ensure_partitions('2026-09-01', '2026-08-01')$$,
    '22023',
    'through before since should raise SQLSTATE 22023'
);

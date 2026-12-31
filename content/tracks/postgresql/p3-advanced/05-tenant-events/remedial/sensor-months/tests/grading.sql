GRANT USAGE ON SCHEMA dojo TO PUBLIC;
\set rows 'INSERT INTO readings VALUES (1, ''a'', ''2026-01-15 00:00+00'', 20), (2, ''b'', ''2026-02-15 00:00+00'', 21), (1, ''c'', ''2026-02-16 00:00+00'', 22)'

SELECT dojo.script_eq(
    'midnight belongs to the month that begins',
    'schema.sql',
    $$SELECT tableoid::regclass::text, sensor FROM readings$$,
    $$VALUES ('readings_2026_01', 'a'), ('readings_2026_02', 'b'), ('readings_rest', 'c')$$,
    after => $$INSERT INTO readings VALUES (1, 'a', '2026-01-01 00:00+00', 20), (1, 'b', '2026-02-01 00:00+00', 20),
                                           (1, 'c', '2026-03-01 00:00+00', 20)$$
);

SELECT dojo.script_fails(
    'the same reading twice is refused', 'schema.sql',
    $$INSERT INTO readings VALUES (1, 'a', '2026-01-15 00:00+00', 5)$$, '23505',
    'primary key: owner_id, sensor, at', after => :'rows'
);

SELECT dojo.script_ok(
    'a query for one month reads one partition', 'schema.sql',
    $$SELECT dojo.plan($q$SELECT * FROM readings WHERE at >= '2026-02-01 00:00+00' AND at < '2026-03-01 00:00+00'$q$)
             !~ 'readings_(2026_01|rest)'$$,
    'the partitions have the wrong bounds'
);

SELECT dojo.script_eq(
    'an owner sees their own rows', 'policy.sql',
    $$SELECT sensor FROM readings$$, $$VALUES ('a'), ('c')$$,
    setup => $$SELECT dojo.run_file('schema.sql'); $$ || :'rows',
    after => $$SET LOCAL app.owner_id = '1'; SET LOCAL ROLE grower$$
);

SELECT dojo.script_eq(
    'without an owner there are no rows', 'policy.sql',
    $$SELECT count(*) FROM readings$$, $$VALUES (0)$$,
    setup => $$SELECT dojo.run_file('schema.sql'); $$ || :'rows',
    after => $$SET LOCAL app.owner_id = ''; SET LOCAL ROLE grower$$
);

SELECT dojo.script_fails(
    'a grower cannot write', 'policy.sql',
    $$INSERT INTO readings VALUES (1, 'z', now(), 1)$$, '42501',
    'grower may only SELECT',
    setup => $$SELECT dojo.run_file('schema.sql')$$,
    after => $$SET LOCAL app.owner_id = '1'; SET LOCAL ROLE grower$$
);

SELECT dojo.script_ok(
    'January is gone and February stays', 'drop_january.sql',
    $$SELECT (SELECT count(*) FROM readings) = 2 AND to_regclass('readings_2026_01') IS NULL$$,
    'detach readings_2026_01 and drop it',
    setup => $$SELECT dojo.run_file('schema.sql'); $$ || :'rows'
);

SELECT dojo.query_eq(
    'an empty table does not divide by zero',
    'dead_share.sql',
    $$VALUES ('sessions', 66.7), ('clicks', 30.0)$$,
    ordered => true,
    setup => $$INSERT INTO table_stats VALUES ('empty', 0, 0)$$
);

SELECT dojo.script_eq(
    'counters has the three columns',
    'counters.sql',
    $$SELECT attname, format_type(atttypid, atttypmod), attnotnull FROM pg_attribute
      WHERE attrelid = 'counters'::regclass AND attnum > 0 ORDER BY attnum$$,
    $$VALUES ('page_id'::name, 'bigint', true), ('views', 'bigint', true),
             ('updated_at', 'timestamp with time zone', true)$$,
    ordered => true
);

SELECT dojo.script_ok(
    'nine of ten updates are HOT',
    'counters.sql',
    $$SELECT n_tup_upd = 600 AND n_tup_hot_upd >= 540 FROM pg_stat_xact_user_tables WHERE relname = 'counters'$$,
    'the updates also wrote to an index: is there free space on the page, and is views or updated_at indexed?',
    after => $$INSERT INTO counters SELECT i, 0, now() FROM generate_series(1, 5000) AS i;
               UPDATE counters SET views = views + 1, updated_at = now() WHERE page_id % 25 < 3$$
);

SELECT dojo.script_ok(
    'the page keeps between 20% and 50% free',
    'counters.sql',
    $$SELECT substring(array_to_string(reloptions, ',') FROM 'fillfactor=(\d+)')::integer BETWEEN 50 AND 80
      FROM pg_class WHERE oid = 'counters'::regclass$$,
    'set a fillfactor of 50 to 80'
);

SELECT dojo.script_ok(
    'clicks has its own trigger and keeps its fillfactor',
    'autovacuum.sql',
    $$SELECT reloptions @> ARRAY['autovacuum_vacuum_threshold=500', 'fillfactor=90']
             AND substring(array_to_string(reloptions, ',') FROM 'autovacuum_vacuum_scale_factor=([0-9.]+)')::numeric = 0.02
      FROM pg_class WHERE oid = 'clicks'::regclass$$,
    'want threshold 500, scale factor 0.02 and the old fillfactor'
);

SELECT dojo.script_ok(
    'autovacuum is off for the archive only',
    'autovacuum.sql',
    $$SELECT (SELECT array_to_string(reloptions, ',') ~ 'autovacuum_enabled=(false|off|0)' FROM pg_class WHERE oid = 'archive'::regclass)
         AND (SELECT array_to_string(reloptions, ',') !~ 'autovacuum_enabled' FROM pg_class WHERE oid = 'clicks'::regclass)$$,
    'turn it off for archive and leave it on for clicks'
);

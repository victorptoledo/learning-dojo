SELECT dojo.script_fails(
    'two things cannot wait in one locker', 'indexes.sql',
    $$INSERT INTO found VALUES (100001, now(), 'Hat', 7, false)$$, '23505',
    'locker 7 already holds something'
);

SELECT dojo.script_ok(
    'returned things share a locker', 'indexes.sql',
    $$SELECT count(*) = 100001 FROM found$$,
    'the rule is only for things that were not returned',
    after => $$INSERT INTO found VALUES (100001, now(), 'Hat', 7, true)$$
);

SELECT dojo.script_ok(
    'the description comes from the index alone', 'indexes.sql',
    $$SELECT dojo.plan($q$SELECT description FROM found WHERE locker = 42$q$) ~ 'Index Only Scan'$$,
    'the plan still visits the table for the description',
    after => 'ANALYZE found'
);

SELECT dojo.script_ok(
    'an hour of finds uses the BRIN index', 'indexes.sql',
    $$SELECT dojo.plan($q$SELECT count(*) FROM found WHERE found_at >= '2026-03-01 10:00+00' AND found_at < '2026-03-01 11:00+00'$q$)
             !~ 'Seq Scan'
         AND EXISTS (SELECT 1 FROM pg_class AS i JOIN pg_am AS a ON a.oid = i.relam JOIN pg_index AS x ON x.indexrelid = i.oid
                     WHERE x.indrelid = 'found'::regclass AND a.amname = 'brin' AND pg_relation_size(i.oid) < 100000)$$,
    'want a small BRIN index on found_at that the plan uses',
    after => 'ANALYZE found'
);

SELECT dojo.script_ok(
    'four new indexes and the same data', 'indexes.sql',
    $$SELECT (SELECT count(*) FROM pg_index WHERE indrelid = 'found'::regclass) = 5
         AND (SELECT count(*) FROM found WHERE NOT returned) = 500$$,
    'want exactly four new indexes'
);

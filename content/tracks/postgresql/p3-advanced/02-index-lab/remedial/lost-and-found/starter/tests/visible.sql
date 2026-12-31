SELECT dojo.script_ok(
    'a fragment of the description comes from an index',
    'indexes.sql',
    $$SELECT dojo.plan($q$SELECT id FROM found WHERE description ILIKE '%umbrella 777%'$q$) !~ 'Seq Scan'$$,
    'the search still reads the whole table',
    after => 'ANALYZE found'
);

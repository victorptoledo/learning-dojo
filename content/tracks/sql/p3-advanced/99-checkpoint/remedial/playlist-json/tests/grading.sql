SELECT dojo.query_eq(
    'numbers sort as numbers and ties by title',
    'longest_songs.sql',
    $$VALUES ('Evening', 'Fog', 1000), ('Late', 'Dawn', 999), ('Evening', 'Moon', 310), ('Morning', 'Sun', 310)$$,
    ordered => true,
    setup => $$UPDATE playlists SET name = 'Late', data = '{"songs": [{"title": "Dawn", "seconds": 999}]}' WHERE id = 5$$
);

SELECT dojo.script_ok(
    'the mood search uses an index',
    'index.sql',
    $$SELECT dojo.plan($q$SELECT id FROM playlists WHERE data @> '{"mood": "rare"}'$q$) !~ 'Seq Scan'
         AND current_setting('enable_seqscan') = 'on'$$,
    'the plan still reads the whole table: a B-tree does not serve @>',
    after => 'ANALYZE'
);

SELECT dojo.script_ok(
    'there is one new index',
    'index.sql',
    $$SELECT count(*) = 2 FROM pg_indexes WHERE tablename = 'playlists'$$,
    'want the primary key and one new index'
);

SELECT dojo.query_eq(
    'returns the new version',
    'rename.sql',
    $$VALUES (7, 4)$$
);

SELECT dojo.script_eq(
    'keeps every other key',
    'rename.sql',
    $$SELECT data FROM playlists WHERE id = 7$$,
    $$VALUES ('{"mood": "loud", "cover": "blue.png", "songs": [{"title": "Rain", "seconds": 200}]}'::jsonb)$$
);

SELECT dojo.query_eq(
    'saves nothing when somebody was faster',
    'rename.sql',
    $$SELECT 1, 1 WHERE false$$,
    setup => $$UPDATE playlists SET version = 4, data = data || '{"mood": "sad"}' WHERE id = 7$$
);

SELECT dojo.script_ok(
    'changes no other playlist',
    'rename.sql',
    $$SELECT count(*) = 1 FROM playlists WHERE version <> 3$$,
    'only playlist 7 may change'
);

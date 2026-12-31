SELECT dojo.query_eq(
    'every word must match and doc follows changes',
    'find.sql',
    $$VALUES (3, 'Apple pancakes'), (4, 'Oven fruit')$$,
    ordered => true,
    setup => $$SELECT dojo.run_file('search.sql');
               UPDATE recipes SET title = 'Pear crumble' WHERE id = 1;
               UPDATE recipes SET title = 'Apple pancakes', steps = 'Bake them.' WHERE id = 3$$
);

SELECT dojo.script_ok(
    'doc is stored, generated and has a GIN index',
    'search.sql',
    $$SELECT (SELECT attgenerated = 's' FROM pg_attribute WHERE attrelid = 'recipes'::regclass AND attname = 'doc')
         AND EXISTS (SELECT 1 FROM pg_index AS x JOIN pg_class AS i ON i.oid = x.indexrelid JOIN pg_am AS a ON a.oid = i.relam
                     WHERE x.indrelid = 'recipes'::regclass AND a.amname = 'gin')$$,
    'want GENERATED ALWAYS AS (...) STORED and an index USING gin'
);

SELECT dojo.script_eq(
    'a new title is written down',
    'history.sql',
    $$SELECT * FROM title_history$$,
    $$VALUES (1, 'Apple crumble', 'Crumble')$$,
    after => $$UPDATE recipes SET title = 'Crumble' WHERE id = 1$$
);

SELECT dojo.script_eq(
    'other changes and equal titles write nothing',
    'history.sql',
    $$SELECT count(*) FROM title_history$$,
    $$VALUES (0)$$,
    after => $$UPDATE recipes SET title = title; UPDATE recipes SET steps = 'x' WHERE id = 1$$
);

SELECT dojo.script_eq(
    'one row for each recipe that changed',
    'history.sql',
    $$SELECT recipe_id FROM title_history$$,
    $$VALUES (1), (2), (4)$$,
    after => $$UPDATE recipes SET title = CASE WHEN id = 3 THEN title ELSE upper(title) END$$
);

SELECT dojo.script_eq(
    'returns the servings',
    'servings.sql',
    $$SELECT servings_of(1), servings_of(4)$$,
    $$VALUES (6, 2)$$
);

SELECT dojo.script_fails(
    'an unknown recipe is an error',
    'servings.sql',
    $$SELECT servings_of(99)$$,
    'P0002',
    'returning NULL hides the mistake'
);

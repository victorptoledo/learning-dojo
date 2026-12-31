SELECT dojo.query_eq(
    'finds other forms of the words',
    'find.sql',
    $$VALUES (1, 'Apple crumble'), (4, 'Oven fruit')$$,
    ordered => true,
    setup => $$SELECT dojo.run_file('search.sql')$$
);

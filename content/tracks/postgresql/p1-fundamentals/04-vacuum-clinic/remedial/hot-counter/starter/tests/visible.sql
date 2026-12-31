SELECT dojo.query_eq(
    'finds the tables with many dead rows',
    'dead_share.sql',
    $$VALUES ('sessions', 66.7), ('clicks', 30.0)$$,
    ordered => true
);

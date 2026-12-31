SELECT dojo.query_eq(
    'finds the free water items',
    'free_items.sql',
    $$VALUES (1, 'Kayak'), (4, 'Raft')$$,
    ordered => true
);

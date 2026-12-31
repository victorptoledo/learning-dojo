SELECT dojo.query_eq(
    'three people did not come',
    'missing.sql',
    $$VALUES (DATE '2031-05-05', 'Yoga', 'Bob'), (DATE '2031-05-12', 'Yoga', 'Ada'), (DATE '2031-05-12', 'Yoga', 'Dan')$$,
    ordered => true
);

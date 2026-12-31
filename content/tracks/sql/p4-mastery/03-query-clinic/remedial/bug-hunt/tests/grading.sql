SELECT dojo.query_eq(
    'works when every show was replaced',
    'not_a_replacement.sql',
    $$VALUES ('Hamlet'), ('Medea')$$,
    ordered => true,
    setup => $$UPDATE shows SET replaced_by = 3 WHERE id <> 1$$
);

SELECT dojo.query_eq(
    'every show once, without multiplied seats',
    'show_summary.sql',
    $$VALUES ('Hamlet', 2, 4.3), ('Macbeth', 2, NULL), ('Medea', 0, NULL), ('Tartuffe', 1, 2.0)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'more reviews do not sell more seats',
    'show_summary.sql',
    $$VALUES ('Hamlet', 2, 4.3), ('Macbeth', 2, 1.5), ('Medea', 0, NULL), ('Tartuffe', 1, 2.0)$$,
    ordered => true,
    setup => $$INSERT INTO reviews VALUES (2, 1), (2, 2)$$
);

SELECT dojo.query_eq(
    'two shows with the same title stay apart',
    'show_summary.sql',
    $$VALUES ('Hamlet', 2, 4.3), ('Macbeth', 2, NULL), ('Tartuffe', 0, NULL), ('Tartuffe', 1, 2.0)$$,
    setup => $$UPDATE shows SET title = 'Tartuffe' WHERE id = 4$$
);

SELECT dojo.query_eq(
    'November has thirty whole days',
    'november_sales.sql',
    $$VALUES (3)$$
);

SELECT dojo.query_eq(
    'the last instant counts and the next one does not',
    'november_sales.sql',
    $$VALUES (4)$$,
    setup => $$UPDATE seats SET sold_at = '2026-11-30 23:59:59.999999+00' WHERE show_id = 3 AND seat = 'A2'$$
);

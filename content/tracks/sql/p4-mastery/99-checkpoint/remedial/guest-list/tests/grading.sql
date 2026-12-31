SELECT dojo.script_eq(
    'every valid choice becomes one row',
    'migrate.sql',
    $$SELECT guest_id, dish_id FROM choices$$,
    $$VALUES (1, 2), (1, 3), (2, 1), (2, 3), (3, 1)$$
);

SELECT dojo.script_fails(
    'a choice needs an existing dish', 'migrate.sql',
    $$INSERT INTO choices VALUES (4, 9)$$, '23503', 'dish_id needs a foreign key'
);

SELECT dojo.script_fails(
    'a choice needs an existing guest', 'migrate.sql',
    $$INSERT INTO choices VALUES (99, 1)$$, '23503', 'guest_id needs a foreign key'
);

SELECT dojo.script_fails(
    'a pair appears once', 'migrate.sql',
    $$INSERT INTO choices VALUES (1, 2)$$, '23505', 'the same choice was accepted twice'
);

SELECT dojo.script_ok(
    'the old column is gone', 'migrate.sql',
    $$SELECT NOT EXISTS (SELECT 1 FROM information_schema.columns
                         WHERE table_name = 'guests' AND column_name = 'dish_ids')$$,
    'drop guests.dish_ids'
);

SELECT dojo.script_eq(
    'bills the visits of November only',
    'bill.sql',
    $$SELECT guest_id, month, amount FROM invoices$$,
    $$VALUES (1, DATE '2026-10-01', 5.00), (1, DATE '2026-11-01', 10.00), (2, DATE '2026-11-01', 5.00)$$
);

SELECT dojo.script_eq(
    'a second run updates after a late visit',
    'bill.sql',
    $$SELECT guest_id, month, amount FROM invoices$$,
    $$VALUES (1, DATE '2026-10-01', 5.00), (1, DATE '2026-11-01', 10.00), (2, DATE '2026-11-01', 10.00)$$,
    after => $$INSERT INTO visits VALUES (2, '2026-11-20'); SELECT dojo.run_file('bill.sql')$$
);

SELECT dojo.script_eq(
    'a quote is only a quote',
    'find_guests.sql',
    $$SELECT id FROM find_guests('o''h')$$,
    $$VALUES (1)$$
);

SELECT dojo.script_eq(
    'percent and underscore are only characters',
    'find_guests.sql',
    $$SELECT 'percent', id FROM find_guests('%') UNION ALL SELECT 'underscore', id FROM find_guests('_')$$,
    $$VALUES ('percent', 3), ('underscore', 4)$$
);

SELECT dojo.script_ok(
    'an injection finds nobody',
    'find_guests.sql',
    $$SELECT count(*) = 0 FROM find_guests($q$' OR true OR g.name ILIKE '$q$)$$,
    'the term was executed as SQL'
);

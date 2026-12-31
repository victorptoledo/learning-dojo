SELECT dojo.query_eq(
    'every owner with a debt, also zero',
    'debts.sql',
    $$VALUES ('Bruno', 87.50), ('Ada', 25.50), ('Chen', 0), ('Dora', 0)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a payment lowers the debt',
    'debts.sql',
    $$VALUES ('Ada', 25.50), ('Bruno', 15.00), ('Chen', 0), ('Dora', 0)$$,
    ordered => true,
    setup => $$UPDATE visits SET paid_on = '2026-11-01' WHERE id IN (3, 6)$$
);

SELECT dojo.script_eq(
    'old debts get a reminder and an existing one is updated',
    'reminders.sql',
    $$SELECT owner_id, amount FROM reminders$$,
    $$VALUES (2, 72.50)$$
);

SELECT dojo.script_eq(
    'a visit of exactly 30 days ago is not old yet',
    'reminders.sql',
    $$SELECT owner_id, amount FROM reminders$$,
    $$VALUES (1, 25.50), (2, 72.50)$$,
    setup => $$UPDATE visits SET seen_on = '2026-10-15' WHERE id = 2;
               INSERT INTO visits VALUES (7, 4, '2026-10-16', 99.00, NULL)$$
);

SELECT dojo.script_ok(
    'reminders can run twice',
    'reminders.sql',
    $$SELECT count(*) = 1 AND sum(amount) = 72.50 FROM reminders$$,
    'the second run must leave the same reminders',
    after => $$SELECT dojo.run_file('reminders.sql')$$
);

SELECT dojo.script_eq(
    'free visits need no reminder',
    'reminders.sql',
    $$SELECT owner_id, amount FROM reminders$$,
    $$VALUES (2, 72.50)$$,
    setup => $$INSERT INTO visits VALUES (7, 4, '2026-01-01', 0, NULL)$$
);

SELECT dojo.script_eq(
    'owner 2 pays the open visits of all pets',
    'payment.sql',
    $$SELECT id, paid_on FROM visits$$,
    $$VALUES (1, DATE '2026-08-01'), (2, NULL), (3, DATE '2026-11-15'), (4, DATE '2026-11-15'),
             (5, DATE '2026-07-20'), (6, DATE '2026-11-15')$$
);

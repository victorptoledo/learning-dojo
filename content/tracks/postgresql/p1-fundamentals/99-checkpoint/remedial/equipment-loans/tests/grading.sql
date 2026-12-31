SELECT dojo.query_eq(
    'a loan in the middle of the days counts',
    'free_items.sql',
    $$VALUES (1, 'Kayak')$$,
    ordered => true,
    setup => $$INSERT INTO loans VALUES (9, 4, 'Dora', '[2026-07-11,2026-07-12)')$$
);

SELECT dojo.query_eq(
    'days of every item',
    'days_lent.sql',
    $$VALUES ('Kayak', 11), ('Canoe', 8), ('Tent', 1), ('Raft', 0)$$,
    ordered => true
);

SELECT dojo.script_fails(
    'refuses two loans of an item on a day', 'rules.sql',
    $$INSERT INTO loans VALUES (9, 1, 'Dora', '[2026-07-09,2026-07-11)')$$, '23P01',
    'item 1 was lent twice on 9 July'
);

SELECT dojo.script_ok(
    'a new loan may begin when the last one ends', 'rules.sql',
    $$SELECT count(*) = 6 FROM loans$$,
    'back to back loans and loans of other items are fine',
    after => $$INSERT INTO loans VALUES (9, 1, 'Dora', '[2026-07-10,2026-07-13)'), (10, 4, 'Dora', '[2026-07-01,2026-07-13)')$$
);

SELECT dojo.script_fails(
    'refuses a borrower made of spaces', 'rules.sql',
    $$INSERT INTO loans VALUES (9, 4, '   ', '[2026-07-10,2026-07-13)')$$, '23514',
    'the name is empty'
);

SELECT dojo.script_ok(
    'the column uses the domain', 'rules.sql',
    $$SELECT format_type(atttypid, atttypmod) = 'borrower_name' FROM pg_attribute
      WHERE attrelid = 'loans'::regclass AND attname = 'borrower'$$,
    'loans.borrower must have the type borrower_name'
);

SELECT dojo.script_ok(
    'kiosk logs in with a timeout', 'role.sql',
    $$SELECT rolcanlogin AND NOT rolsuper AND rolconfig @> ARRAY['statement_timeout=3s'] FROM pg_roles WHERE rolname = 'kiosk'$$,
    'want a LOGIN role with statement_timeout = 3s'
);

SELECT dojo.query_eq(
    'falls back to an older backup',
    'pick_backup.sql',
    $$VALUES ('thursday')$$,
    setup => $$UPDATE backups SET finished_at = NULL WHERE label = 'friday-night'$$
);

SELECT dojo.query_eq(
    'measures the lag in MB',
    'lag.sql',
    $$VALUES ('rome', 1280), ('madrid', 256), ('lisbon', 0), ('paris', NULL)$$,
    ordered => true
);

SELECT dojo.script_eq(
    'brings back the members and touches nobody else',
    'undo.sql',
    $$SELECT id, name, city FROM members$$,
    $$VALUES (1, 'Ada', 'Porto'), (2, 'Bruno', 'Faro'), (3, 'Chen', 'Porto'), (4, 'Dora', 'Braga'), (5, 'Emil', 'Porto')$$
);

SELECT dojo.script_eq(
    'brings back their fees only',
    'undo.sql',
    $$SELECT id, member_id, amount FROM fees$$,
    $$VALUES (1, 1, 10.00), (2, 2, 20.00), (3, 3, 30.00), (4, 1, 15.00)$$
);

SELECT dojo.script_ok(
    'a second run changes nothing',
    'undo.sql',
    $$SELECT (SELECT count(*) FROM members) = 5 AND (SELECT sum(amount) FROM fees) = 75$$,
    'the file must be safe to run again',
    after => $$SELECT dojo.run_file('undo.sql')$$
);

SELECT dojo.script_ok(
    'a member who signed up again keeps the new data',
    'undo.sql',
    $$SELECT (SELECT city FROM members WHERE id = 1) = 'Evora' AND (SELECT count(*) FROM fees) = 4$$,
    'a row that exists now must stay as it is',
    setup => $$INSERT INTO members (id, name, city) OVERRIDING SYSTEM VALUE VALUES (1, 'Ada', 'Evora')$$
);

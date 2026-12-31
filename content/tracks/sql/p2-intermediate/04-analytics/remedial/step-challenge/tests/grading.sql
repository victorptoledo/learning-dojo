SELECT dojo.query_eq(
    'without a tie there is a second place',
    'team_podium.sql',
    $$VALUES ('blue', 'Dora', 12000, 1), ('blue', 'Fay', 10000, 2),
             ('red', 'Ada', 20001, 1), ('red', 'Bruno', 20000, 2)$$,
    ordered => true,
    setup => $$UPDATE steps SET steps = 5001 WHERE person_id = 1 AND day = '2026-11-01'$$
);

SELECT dojo.query_eq(
    'a tie for the second place shows both',
    'team_podium.sql',
    $$VALUES ('blue', 'Dora', 12000, 1), ('blue', 'Emil', 10000, 2), ('blue', 'Fay', 10000, 2),
             ('red', 'Ada', 20000, 1), ('red', 'Bruno', 20000, 1)$$,
    ordered => true,
    setup => $$UPDATE steps SET steps = 10000 WHERE person_id = 5$$
);

SELECT dojo.query_eq(
    'change and running total of each person',
    'daily_change.sql',
    $$VALUES ('Ada', DATE '2026-11-01', 5000, NULL, 5000), ('Ada', DATE '2026-11-02', 8000, 3000, 13000),
             ('Ada', DATE '2026-11-04', 7000, -1000, 20000),
             ('Bruno', DATE '2026-11-01', 9000, NULL, 9000), ('Bruno', DATE '2026-11-02', 11000, 2000, 20000),
             ('Chen', DATE '2026-11-01', 4000, NULL, 4000),
             ('Dora', DATE '2026-11-01', 6000, NULL, 6000), ('Dora', DATE '2026-11-03', 6000, 0, 12000),
             ('Emil', DATE '2026-11-02', 3000, NULL, 3000), ('Fay', DATE '2026-11-02', 10000, NULL, 10000)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'invitations go as deep as they need',
    'invitations.sql',
    $$VALUES ('Ada', 0), ('Bruno', 1), ('Emil', 1), ('Chen', 2), ('Fay', 3)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a new guest far down the chain',
    'invitations.sql',
    $$VALUES ('Ada', 0), ('Bruno', 1), ('Emil', 1), ('Chen', 2), ('Fay', 3), ('Gil', 4)$$,
    ordered => true,
    setup => $$INSERT INTO people VALUES (7, 'Gil', 'red', 6), (8, 'Hana', 'blue', 4)$$
);

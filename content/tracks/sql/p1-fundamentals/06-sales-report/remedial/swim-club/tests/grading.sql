SELECT dojo.query_eq(
    'every member appears, also without visits',
    'member_visits.sql',
    $$VALUES ('Ada', 3, 2500), ('Bruno', 2, 1025), ('Dora', 2, 1000), ('Chen', 1, 0), ('Emil', 0, 0)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'two members with the same name stay apart',
    'member_visits.sql',
    $$VALUES ('Ada', 3, 2500), ('Ada', 2, 1025), ('Dora', 2, 1000), ('Chen', 1, 0), ('Emil', 0, 0)$$,
    ordered => true,
    setup => $$UPDATE members SET name = 'Ada' WHERE id = 2$$
);

SELECT dojo.query_eq(
    'a visit without metres is still a visit',
    'never_came.sql',
    $$VALUES ('Fay')$$,
    ordered => true,
    setup => $$INSERT INTO visits VALUES (5, 4, NULL); INSERT INTO members VALUES (6, 'Fay', 'Porto')$$
);

SELECT dojo.query_eq(
    'the pools with three visits or more',
    'busy_pools.sql',
    $$VALUES ('North', 4, 675.0), ('South', 3, 1150.0)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a pool where nothing was measured has no average',
    'busy_pools.sql',
    $$VALUES ('Lido', 3, NULL::numeric), ('North', 4, 675.0), ('South', 3, 1150.0)$$,
    ordered => true,
    setup => $$UPDATE visits SET metres = NULL WHERE session_id = 4;
               INSERT INTO visits VALUES (1, 4, NULL), (2, 4, NULL)$$
);

SELECT dojo.query_eq(
    'the average is rounded to one decimal',
    'busy_pools.sql',
    $$VALUES ('North', 4, 675.0), ('South', 4, 800.3)$$,
    ordered => true,
    setup => $$INSERT INTO visits VALUES (5, 2, 101)$$
);

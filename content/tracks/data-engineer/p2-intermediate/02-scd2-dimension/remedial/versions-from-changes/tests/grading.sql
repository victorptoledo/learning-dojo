SELECT dojo.query_eq(
    'only the last change of a day counts',
    'history.sql',
    $$VALUES (1, 'basic', 1000, DATE '2031-01-01', DATE '2031-01-05', false), (1, 'pro', 2500, DATE '2031-01-05', DATE '9999-12-31', true)$$,
    ordered => true,
    setup => $$TRUNCATE plan_changes; INSERT INTO plan_changes VALUES
        (9, 1, 'pro', 2500, '2031-01-05'), (1, 1, 'x', 1, '2031-01-01'), (2, 1, 'basic', 1000, '2031-01-01'),
        (3, 1, 'pro', 2500, '2031-01-03'), (4, 1, 'basic', 1000, '2031-01-03')$$
);

SELECT dojo.query_eq(
    'a plan that comes back, and a new price',
    'history.sql',
    $$VALUES (1, 'a', 1, DATE '2031-01-01', DATE '2031-01-02', false), (1, 'b', 1, DATE '2031-01-02', DATE '2031-01-03', false),
             (1, 'a', 1, DATE '2031-01-03', DATE '2031-01-04', false), (1, 'a', 2, DATE '2031-01-04', DATE '9999-12-31', true)$$,
    ordered => true,
    setup => $$TRUNCATE plan_changes; INSERT INTO plan_changes VALUES
        (1, 1, 'a', 1, '2031-01-01'), (2, 1, 'b', 1, '2031-01-02'), (3, 1, 'a', 1, '2031-01-03'), (4, 1, 'a', 2, '2031-01-04')$$
);

SELECT dojo.query_eq(
    'NULL is a value here, also in the first version',
    'history.sql',
    $$VALUES (1, NULL::text, NULL::integer, DATE '2031-01-01', DATE '2031-01-03', false), (1, 'a', NULL, DATE '2031-01-03', DATE '2031-01-04', false),
             (1, 'a', 5, DATE '2031-01-04', DATE '2031-01-05', false), (1, NULL, 5, DATE '2031-01-05', DATE '9999-12-31', true)$$,
    ordered => true,
    setup => $$TRUNCATE plan_changes; INSERT INTO plan_changes VALUES
        (1, 1, NULL, NULL, '2031-01-01'), (2, 1, NULL, NULL, '2031-01-02'), (3, 1, 'a', NULL, '2031-01-03'), (4, 1, 'a', 5, '2031-01-04'), (5, 1, NULL, 5, '2031-01-05')$$
);

SELECT dojo.query_eq(
    'the plan of that day, and the first day belongs to it',
    'visits_by_plan.sql',
    $$VALUES ('pro', 2::bigint), ('basic', 1)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'too early, unknown and paused members',
    'visits_by_plan.sql',
    $$VALUES ('none', 4::bigint), ('basic', 2), ('pro', 2)$$,
    ordered => true,
    setup => $$INSERT INTO plan_changes VALUES (10, 1, NULL, 0, '2031-04-01');
               INSERT INTO visits VALUES (10, 1, '2030-12-31'), (11, 7, '2031-03-05'), (12, 1, '2031-04-01'), (13, 1, '2031-01-01'), (14, 1, '2031-09-09')$$
);

SELECT dojo.query_eq(
    'coming on another day or to another course is not the same',
    'missing.sql',
    $$VALUES (DATE '2031-05-05', 'Yoga', 'Bob'), (DATE '2031-05-06', 'Chess', 'Bob'), (DATE '2031-05-06', 'Yoga', 'Cleo'),
             (DATE '2031-05-12', 'Yoga', 'Ada'), (DATE '2031-05-12', 'Yoga', 'Dan')$$,
    ordered => true,
    setup => $$INSERT INTO fact_signup VALUES (20310506, 1, 3), (20310506, 3, 2)$$
);

SELECT dojo.query_eq(
    'nobody has signed up',
    'missing.sql',
    $$SELECT DATE '2031-05-05', ''::text, ''::text WHERE false$$,
    setup => $$TRUNCATE fact_signup$$
);

SELECT dojo.query_eq(
    'every course has its row',
    'courses.sql',
    $$VALUES ('Boxing', 2::bigint, 2::bigint, 1::bigint, 100), ('Chess', 0, 0, 0, NULL), ('Dance', 0, 0, 1, NULL), ('Yoga', 6, 3, 1, 50)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'the rate is rounded, and it can be zero',
    'courses.sql',
    $$VALUES ('Boxing', 3::bigint, 2::bigint, 1::bigint, 67), ('Chess', 1, 0, 0, 0), ('Dance', 0, 0, 1, NULL), ('Yoga', 6, 3, 1, 50)$$,
    ordered => true,
    setup => $$INSERT INTO fact_signup VALUES (20310512, 2, 2), (20310512, 3, 2)$$
);

SELECT dojo.query_eq(
    'nobody has come yet',
    'courses.sql',
    $$VALUES ('Boxing', 2::bigint, 0::bigint, 0::bigint, 0), ('Chess', 0, 0, 0, NULL), ('Dance', 0, 0, 0, NULL), ('Yoga', 6, 0, 0, 0)$$,
    ordered => true,
    setup => $$TRUNCATE fact_attendance$$
);

SELECT dojo.query_eq(
    'the change without a change is no version',
    'history.sql',
    $$VALUES (1, 'basic', 1000, DATE '2031-01-01', DATE '2031-03-01', false), (1, 'pro', 2500, DATE '2031-03-01', DATE '9999-12-31', true),
             (2, 'pro', 2500, DATE '2031-03-01', DATE '9999-12-31', true)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'finds the statements that take the time',
    'slow_share.sql',
    $$VALUES ('SELECT ... FROM parcels WHERE street = $1', 45.0, 0.50), ('SELECT ... FROM report', 30.0, 10000.00)$$,
    ordered => true
);

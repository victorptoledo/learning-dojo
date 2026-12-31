SELECT dojo.query_eq(
    'finds the member who never came',
    'never_came.sql',
    $$VALUES ('Emil')$$,
    ordered => true
);

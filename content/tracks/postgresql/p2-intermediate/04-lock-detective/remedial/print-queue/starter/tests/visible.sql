SELECT dojo.query_eq(
    'takes a free advisory lock',
    'one_at_a_time.sql',
    $$VALUES (true)$$
);

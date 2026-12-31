CREATE FUNCTION pg_temp.estimate(query text) RETURNS numeric LANGUAGE plpgsql AS $$
DECLARE
    result json;
BEGIN
    EXECUTE 'EXPLAIN (FORMAT JSON) ' || query INTO result;
    RETURN (result -> 0 -> 'Plan' ->> 'Plan Rows')::numeric;
END
$$;

SELECT dojo.script_ok(
    'the planner expects about 1000 cars',
    'statistics.sql',
    $$SELECT pg_temp.estimate($q$SELECT * FROM cars WHERE brand = 'brand 3' AND model = 'model 13'$q$) BETWEEN 800 AND 1200$$,
    'the estimate is still far from 1000 rows',
    after => 'ANALYZE cars'
);

SELECT dojo.script_ok(
    'adds statistics and no index',
    'statistics.sql',
    $$SELECT (SELECT count(*) FROM pg_index WHERE indrelid = 'cars'::regclass) = 1
         AND (SELECT count(*) FROM pg_statistic_ext WHERE stxrelid = 'cars'::regclass) = 1
         AND (SELECT count(*) FROM cars) = 20000$$,
    'want CREATE STATISTICS and nothing else'
);

SELECT dojo.query_eq(
    'the rare colours',
    'rare_colours.sql',
    $$VALUES ('gold', 2.0), ('red', 8.0)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'reads the statistics and not the table, of the right schema',
    'rare_colours.sql',
    $$VALUES ('gold', 2.0), ('red', 8.0)$$,
    ordered => true,
    setup => $$DELETE FROM cars WHERE colour = 'gold'; CREATE SCHEMA other;
               CREATE TABLE other.cars AS SELECT 'c' || i % 50 AS colour FROM generate_series(1, 1000) AS i; ANALYZE other.cars$$
);

SELECT dojo.query_eq(
    'a perfect estimate is 1.0 times off',
    'top_node.sql',
    $$VALUES (4, 'Limit', 7, 7, 1.0), (5, 'Result', 0, 0, 1.0)$$,
    ordered => true,
    setup => $$DELETE FROM plans; INSERT INTO plans VALUES
        (5, '{"Plan": {"Node Type": "Result", "Plan Rows": 0, "Actual Rows": 0}}'),
        (4, '{"Plan": {"Node Type": "Limit", "Plan Rows": 7, "Actual Rows": 7}}')$$
);

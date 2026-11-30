-- Stage 3 contract: three report queries over sales, after files loaded through load.sql.

CREATE OR REPLACE FUNCTION dojo.stage_file(name text) RETURNS void
LANGUAGE plpgsql AS $f$
BEGIN
    EXECUTE format('COPY staging_orders FROM %L WITH (FORMAT csv, HEADER true)',
                   current_setting('dojo.dir') || '/tests/data/' || name);
END
$f$;

-- schema.sql, then each file through the learner's load.sql.
CREATE OR REPLACE FUNCTION dojo.load_files(VARIADIC names text[]) RETURNS void
LANGUAGE plpgsql AS $f$
DECLARE
    name text;
BEGIN
    PERFORM dojo.run_file('schema.sql');
    FOREACH name IN ARRAY names LOOP
        PERFORM dojo.stage_file(name);
        PERFORM dojo.run_file('load.sql');
    END LOOP;
END
$f$;

SELECT dojo.query_eq(
    'the daily summary has one row per day and store',
    'daily_summary.sql',
    $$VALUES (date '2026-11-02', 'EAST', 1, 2, 4.20), (date '2026-11-02', 'NORTH', 2, 5, 14.90),
             (date '2026-11-02', 'SOUTH', 1, 3, 9.00), (date '2026-11-03', 'EAST', 1, 2, 13.00),
             (date '2026-11-03', 'NORTH', 1, 2, 6.00), (date '2026-11-04', 'NORTH', 1, 5, 10.50),
             (date '2026-11-04', 'SOUTH', 2, 2, 20.10), (date '2026-11-05', 'EAST', 1, 3, 6.30),
             (date '2026-11-05', 'NORTH', 1, 1, 3.00), (date '2026-11-05', 'SOUTH', 1, 2, 13.00)$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv')$$
);

SELECT dojo.query_eq(
    'the daily summary follows a re-sent day',
    'daily_summary.sql',
    $$VALUES (date '2026-11-03', 'EAST', 1, 2, 13.00), (date '2026-11-03', 'NORTH', 1, 2, 6.00),
             (date '2026-11-03', 'SOUTH', 1, 1, 4.50)$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv', 'resent_nov3.csv');
               DELETE FROM sales WHERE sale_date <> date '2026-11-03'$$
);

SELECT dojo.query_eq(
    'the product ranking puts the best first and breaks ties by name',
    'product_ranking.sql',
    $$VALUES ('Sourdough loaf', 5, 32.50, 32.5), ('Croissant', 15, 31.50, 31.5),
             ('Baguette', 6, 18.00, 18.0), ('Cake, carrot', 1, 18.00, 18.0)$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv')$$
);

SELECT dojo.query_eq(
    'the share is rounded to one decimal',
    'product_ranking.sql',
    $$VALUES ('Sourdough loaf', 5, 32.50, 31.1), ('Croissant', 15, 31.50, 30.1),
             ('Baguette', 6, 18.00, 17.2), ('Cake, carrot', 1, 18.00, 17.2),
             ('Rye', 1, 4.50, 4.3)$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv', 'resent_nov3.csv')$$
);

SELECT dojo.query_eq(
    'missing files are the store-days with no sale',
    'missing_files.sql',
    $$VALUES (date '2026-11-03', 'SOUTH'), (date '2026-11-04', 'EAST')$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv')$$
);

SELECT dojo.query_eq(
    'a file that arrives later closes the gap',
    'missing_files.sql',
    $$VALUES (date '2026-11-04', 'EAST')$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv', 'resent_nov3.csv')$$
);

SELECT dojo.query_eq(
    'a day nobody sold is missing for every store',
    'missing_files.sql',
    $$VALUES (date '2026-11-03', 'SOUTH'), (date '2026-11-04', 'EAST'),
             (date '2026-11-06', 'EAST'), (date '2026-11-06', 'NORTH'), (date '2026-11-06', 'SOUTH'),
             (date '2026-11-07', 'EAST'), (date '2026-11-07', 'SOUTH')$$,
    ordered => true,
    setup => $$SELECT dojo.load_files('week.csv', 'nov7.csv')$$
);

SELECT dojo.query_eq(
    'with no sales nothing is missing',
    'missing_files.sql',
    $$SELECT NULL::date, NULL::text WHERE false$$,
    setup => $$SELECT dojo.run_file('schema.sql')$$
);

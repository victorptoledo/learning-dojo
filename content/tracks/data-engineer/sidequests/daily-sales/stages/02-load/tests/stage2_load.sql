-- Stage 2 contract: schema.sql creates staging_orders and sales; load.sql replaces the staged
-- days in sales and empties staging. The clean files in tests/data are in the format stage 1
-- writes; dojo.stage_file copies one into staging_orders the way \copy would.

CREATE OR REPLACE FUNCTION dojo.stage_file(name text) RETURNS void
LANGUAGE plpgsql AS $f$
BEGIN
    EXECUTE format('COPY staging_orders FROM %L WITH (FORMAT csv, HEADER true)',
                   current_setting('dojo.dir') || '/tests/data/' || name);
END
$f$;

SELECT dojo.script_eq(
    'a clean file fits the staging table',
    'schema.sql',
    $$SELECT count(*), sum(quantity * unit_price) FROM staging_orders$$,
    $$VALUES (5, 61.90)$$,
    after => $$SELECT dojo.stage_file('day1.csv')$$
);

SELECT dojo.script_eq(
    'loads a day into sales',
    'load.sql',
    $$SELECT order_id, sale_date, store, product, quantity, unit_price FROM sales$$,
    $$VALUES ('N-101', date '2026-11-02', 'NORTH', 'Sourdough loaf', 2, 6.50),
             ('N-102', date '2026-11-02', 'NORTH', 'Croissant', 3, 2.10),
             ('S-201', date '2026-11-02', 'SOUTH', 'Baguette', 4, 3.00),
             ('S-202', date '2026-11-02', 'SOUTH', 'Cake, carrot', 1, 18.00),
             ('E-301', date '2026-11-02', 'EAST', 'Croissant', 6, 2.10)$$,
    setup => $$SELECT dojo.run_file('schema.sql'); SELECT dojo.stage_file('day1.csv')$$
);

SELECT dojo.script_eq(
    'staging is empty after the load',
    'load.sql',
    $$SELECT count(*) FROM staging_orders$$,
    $$VALUES (0)$$,
    setup => $$SELECT dojo.run_file('schema.sql'); SELECT dojo.stage_file('day1.csv')$$
);

SELECT dojo.script_eq(
    'loading the same day twice does not double it',
    'load.sql',
    $$SELECT count(*), sum(quantity * unit_price) FROM sales$$,
    $$VALUES (5, 61.90)$$,
    setup => $$SELECT dojo.run_file('schema.sql');
               SELECT dojo.stage_file('day1.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day1.csv')$$
);

SELECT dojo.script_eq(
    'a new day is added and the earlier day stays',
    'load.sql',
    $$SELECT sale_date, count(*), sum(quantity * unit_price) FROM sales GROUP BY sale_date$$,
    $$VALUES (date '2026-11-02', 5, 61.90), (date '2026-11-03', 3, 16.20)$$,
    setup => $$SELECT dojo.run_file('schema.sql');
               SELECT dojo.stage_file('day1.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day2.csv')$$
);

SELECT dojo.script_eq(
    'a corrected day replaces the day: changed, removed and new orders',
    'load.sql',
    $$SELECT order_id, quantity FROM sales WHERE sale_date = date '2026-11-02'$$,
    $$VALUES ('N-101', 3), ('S-201', 4), ('S-202', 1), ('E-301', 6), ('E-304', 2)$$,
    setup => $$SELECT dojo.run_file('schema.sql');
               SELECT dojo.stage_file('day1.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day2.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day1_fixed.csv')$$
);

SELECT dojo.script_eq(
    'a corrected day leaves the other days alone',
    'load.sql',
    $$SELECT order_id FROM sales WHERE sale_date = date '2026-11-03'$$,
    $$VALUES ('N-103'), ('S-203'), ('E-302')$$,
    setup => $$SELECT dojo.run_file('schema.sql');
               SELECT dojo.stage_file('day1.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day2.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day1_fixed.csv')$$
);

SELECT dojo.script_eq(
    'an order that moved to another day is not duplicated',
    'load.sql',
    $$SELECT order_id, sale_date FROM sales$$,
    $$VALUES ('N-101', date '2026-11-02'), ('N-103', date '2026-11-02'),
             ('S-203', date '2026-11-03'), ('E-302', date '2026-11-03')$$,
    setup => $$SELECT dojo.run_file('schema.sql');
               SELECT dojo.stage_file('day1.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('day2.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('moved.csv')$$
);

SELECT dojo.script_eq(
    'nothing staged changes nothing',
    'load.sql',
    $$SELECT count(*) FROM sales$$,
    $$VALUES (5)$$,
    setup => $$SELECT dojo.run_file('schema.sql');
               SELECT dojo.stage_file('day1.csv'); SELECT dojo.run_file('load.sql');
               SELECT dojo.stage_file('empty.csv')$$
);

SELECT dojo.script_fails(
    'an order id is unique in sales',
    'schema.sql',
    $$INSERT INTO sales VALUES ('X-1', '2026-11-02', 'NORTH', 'Rye', 1, 2.00),
                               ('X-1', '2026-11-03', 'NORTH', 'Rye', 1, 2.00)$$,
    '23505',
    'order_id is the primary key of sales'
);

SELECT dojo.script_fails(
    'a quantity of zero is refused',
    'schema.sql',
    $$INSERT INTO sales VALUES ('X-2', '2026-11-02', 'NORTH', 'Rye', 0, 2.00)$$,
    '23514',
    'quantity must be at least 1'
);

SELECT dojo.script_fails(
    'a free product is refused',
    'schema.sql',
    $$INSERT INTO sales VALUES ('X-3', '2026-11-02', 'NORTH', 'Rye', 1, 0)$$,
    '23514',
    'unit_price must be above 0'
);

SELECT dojo.script_fails(
    'a sale needs a store',
    'schema.sql',
    $$INSERT INTO sales VALUES ('X-4', '2026-11-02', NULL, 'Rye', 1, 2.00)$$,
    '23502',
    'store is required'
);

SELECT dojo.script_fails(
    'a sale needs a date',
    'schema.sql',
    $$INSERT INTO sales VALUES ('X-5', NULL, 'NORTH', 'Rye', 1, 2.00)$$,
    '23502',
    'sale_date is required'
);

SELECT dojo.script_ok(
    'staging takes rows a key would refuse',
    'schema.sql',
    $$SELECT (SELECT count(*) FROM staging_orders) = 2$$,
    'staging_orders is a landing table: no primary key or unique constraint on it',
    after => $$INSERT INTO staging_orders VALUES ('Y-1', '2026-11-02', 'NORTH', 'Rye', 1, 2.00),
                                                ('Y-1', '2026-11-02', 'NORTH', 'Rye', 1, 2.00)$$
);

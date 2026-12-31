-- 20 000 generated cars, always the same. The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE cars (
    id     integer PRIMARY KEY,
    brand  text NOT NULL,
    model  text NOT NULL,
    colour text NOT NULL
);

-- 10 brands with 2 models each: model 13 is always of brand 3.
INSERT INTO cars
SELECT i, 'brand ' || i % 10, 'model ' || i % 20,
       CASE WHEN i % 100 < 60 THEN 'white' WHEN i % 100 < 90 THEN 'black' WHEN i % 100 < 98 THEN 'red' ELSE 'gold' END
FROM generate_series(1, 20000) AS i;
ANALYZE cars;

CREATE TABLE plans (id integer PRIMARY KEY, plan jsonb NOT NULL);
INSERT INTO plans VALUES
    (1, '{"Plan": {"Node Type": "Seq Scan", "Plan Rows": 100, "Actual Rows": 1000}}'),
    (2, '{"Plan": {"Node Type": "Sort", "Plan Rows": 50, "Actual Rows": 40, "Plans": [{"Node Type": "Seq Scan", "Plan Rows": 1, "Actual Rows": 90000}]}}'),
    (3, '{"Plan": {"Node Type": "Hash Join", "Plan Rows": 2500, "Actual Rows": 0}}');

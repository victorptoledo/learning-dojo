-- A staged file is a whole day: the days it holds are replaced, the others are untouched.
DELETE FROM sales
WHERE sale_date IN (SELECT sale_date FROM staging_orders)
   OR order_id IN (SELECT order_id FROM staging_orders);

INSERT INTO sales (order_id, sale_date, store, product, quantity, unit_price)
SELECT order_id, sale_date, store, product, quantity, unit_price
FROM staging_orders;

DELETE FROM staging_orders;

-- Every day from the first to the last sale, for every store seen, minus the pairs with a sale.
SELECT d.day::date AS sale_date, s.store
FROM generate_series((SELECT min(sale_date) FROM sales),
                     (SELECT max(sale_date) FROM sales),
                     interval '1 day') AS d(day)
CROSS JOIN (SELECT DISTINCT store FROM sales) AS s
WHERE NOT EXISTS (
    SELECT 1 FROM sales x WHERE x.sale_date = d.day::date AND x.store = s.store
)
ORDER BY sale_date, s.store;

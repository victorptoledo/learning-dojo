SELECT id,
       total,
       round(total / 3, 2) AS first,
       round(total / 3, 2) AS second,
       total - 2 * round(total / 3, 2) AS last
FROM orders
ORDER BY id

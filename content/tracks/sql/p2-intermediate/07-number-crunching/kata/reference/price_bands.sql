SELECT floor(total / 25)::integer * 25 AS band,
       count(*) AS orders
FROM orders
GROUP BY 1
ORDER BY band

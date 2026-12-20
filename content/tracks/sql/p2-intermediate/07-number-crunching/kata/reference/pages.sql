SELECT c.name,
       count(o.id) AS orders,
       ceil(count(o.id) / 3.0)::integer AS pages
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY c.name

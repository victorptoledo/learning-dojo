SELECT id,
       weight_g / 2000 AS full_boxes,
       mod(weight_g, 2000) AS rest_g,
       ceil(weight_g / 2000.0)::integer AS boxes
FROM orders
ORDER BY id

SELECT
    c.line,
    c.item ->> 'sku' AS sku,
    (c.item ->> 'quantity')::integer AS quantity,
    CASE WHEN p.stock >= (c.item ->> 'quantity')::integer
         THEN (c.item ->> 'quantity')::integer * p.price_cents
    END AS line_cents,
    CASE WHEN p.sku IS NULL THEN 'unknown product'
         WHEN p.stock < (c.item ->> 'quantity')::integer THEN 'only ' || p.stock || ' left'
    END AS problem
FROM request AS r
CROSS JOIN LATERAL jsonb_array_elements(r.body -> 'cart') WITH ORDINALITY AS c (item, line)
LEFT JOIN products AS p ON p.sku = c.item ->> 'sku'
ORDER BY c.line;

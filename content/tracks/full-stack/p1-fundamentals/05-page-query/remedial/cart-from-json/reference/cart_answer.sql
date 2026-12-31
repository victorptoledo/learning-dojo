WITH cart AS (
    SELECT c.line, c.item ->> 'sku' AS sku, (c.item ->> 'quantity')::integer AS quantity
    FROM request AS r
    CROSS JOIN LATERAL jsonb_array_elements(r.body -> 'cart') WITH ORDINALITY AS c (item, line)
),
checked AS (
    SELECT
        cart.line,
        cart.sku,
        cart.quantity * p.price_cents AS cents,
        CASE WHEN p.sku IS NULL THEN 'unknown product'
             WHEN p.stock < cart.quantity THEN 'only ' || p.stock || ' left'
        END AS problem
    FROM cart
    LEFT JOIN products AS p ON p.sku = cart.sku
)
SELECT jsonb_build_object(
    'ok', count(problem) = 0,
    'totalCents', coalesce(sum(cents) FILTER (WHERE problem IS NULL), 0),
    'problems', coalesce(
        jsonb_agg(jsonb_build_object('line', line, 'sku', sku, 'text', problem) ORDER BY line) FILTER (WHERE problem IS NOT NULL),
        '[]'::jsonb)
) AS answer
FROM checked;

SELECT dojo.query_eq(
    'two good lines, with the prices of the shop',
    'cart_lines.sql',
    $$VALUES (1::bigint, 'TEA', 2, 900, NULL::text), (2, 'CUP', 1, 1200, NULL)$$,
    ordered => true
);

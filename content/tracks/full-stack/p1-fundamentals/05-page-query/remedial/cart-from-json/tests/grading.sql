SELECT dojo.query_eq(
    'lines with problems',
    'cart_lines.sql',
    $$VALUES (1::bigint, 'POT', 1, NULL::integer, 'only 0 left'), (2, 'X-1', 1, NULL, 'unknown product'),
             (3, 'HONEY', 5, 3500, NULL), (4, 'CUP', 4, NULL, 'only 3 left')$$,
    ordered => true,
    setup => $$UPDATE request SET body = '{"cart": [{"sku": "POT", "quantity": 1}, {"sku": "X-1", "quantity": 1, "price": 5},
        {"sku": "HONEY", "quantity": 5}, {"sku": "CUP", "quantity": 4}]}'$$
);

SELECT dojo.query_eq(
    'an empty cart has no lines',
    'cart_lines.sql',
    $$SELECT 1::bigint, ''::text, 1, 1, ''::text WHERE false$$,
    setup => $$UPDATE request SET body = '{"cart": []}'$$
);

SELECT dojo.query_eq(
    'a good cart as a document',
    'cart_answer.sql',
    $$VALUES ('{"ok": true, "totalCents": 2100, "problems": []}'::jsonb)$$
);

SELECT dojo.query_eq(
    'problems in the order of the cart, and the total of the good lines',
    'cart_answer.sql',
    $$VALUES ('{"ok": false, "totalCents": 3950, "problems": [{"line": 1, "sku": "POT", "text": "only 0 left"},
        {"line": 3, "sku": "CUP", "text": "only 3 left"}, {"line": 4, "sku": "ABC", "text": "unknown product"}]}'::jsonb)$$,
    setup => $$UPDATE request SET body = '{"cart": [{"sku": "POT", "quantity": 1}, {"sku": "HONEY", "quantity": 5},
        {"sku": "CUP", "quantity": 4}, {"sku": "ABC", "quantity": 1}, {"sku": "TEA", "quantity": 1, "price": 0}]}'$$
);

SELECT dojo.query_eq(
    'nothing is good',
    'cart_answer.sql',
    $$VALUES ('{"ok": false, "totalCents": 0, "problems": [{"line": 1, "sku": "ABC", "text": "unknown product"}]}'::jsonb)$$,
    setup => $$UPDATE request SET body = '{"cart": [{"sku": "ABC", "quantity": 1}]}'$$
);

SELECT dojo.query_eq(
    'an empty cart is fine',
    'cart_answer.sql',
    $$VALUES ('{"ok": true, "totalCents": 0, "problems": []}'::jsonb)$$,
    setup => $$UPDATE request SET body = '{"cart": []}'$$
);

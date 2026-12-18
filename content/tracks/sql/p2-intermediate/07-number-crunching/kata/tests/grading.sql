-- pages.sql
SELECT dojo.query_eq(
    'counts pages of three orders, rounding up',
    'pages.sql',
    $$VALUES ('Ada Lovelace', 5, 2), ('Alan Turing', 1, 1), ('Grace Hopper', 3, 1), ('Linus Torvalds', 0, 0)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a fourth order opens a second page',
    'pages.sql',
    $$VALUES ('Ada Lovelace', 5, 2), ('Alan Turing', 1, 1), ('Grace Hopper', 4, 2), ('Linus Torvalds', 0, 0)$$,
    ordered => true,
    setup => $$INSERT INTO orders VALUES (10, 2, '2026-11-25', 5.00, 100)$$
);

-- boxes.sql
SELECT dojo.query_eq(
    'packs each order in boxes of 2,000 g',
    'boxes.sql',
    $$VALUES (1, 1, 500, 2), (2, 2, 0, 2), (3, 0, 1, 1), (4, 0, 0, 0), (5, 3, 100, 4),
             (6, 0, 1999, 1), (7, 1, 0, 1), (8, 0, 150, 1), (9, 1, 1999, 2)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a heavy order needs many boxes',
    'boxes.sql',
    $$VALUES (1, 1, 500, 2), (2, 2, 0, 2), (3, 0, 1, 1), (4, 0, 0, 0), (5, 3, 100, 4),
             (6, 0, 1999, 1), (7, 1, 0, 1), (8, 0, 150, 1), (9, 1, 1999, 2), (10, 12, 1, 13)$$,
    ordered => true,
    setup => $$INSERT INTO orders VALUES (10, 3, '2026-11-25', 300.00, 24001)$$
);

-- price_bands.sql
SELECT dojo.query_eq(
    'groups orders in price bands of 25',
    'price_bands.sql',
    $$VALUES (0, 4), (25, 1), (50, 2), (75, 1), (100, 1)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a band appears only when an order falls in it',
    'price_bands.sql',
    $$VALUES (0, 4), (25, 1), (50, 2), (75, 1), (100, 1), (225, 2)$$,
    ordered => true,
    setup => $$INSERT INTO orders VALUES (10, 3, '2026-11-25', 225.00, 0), (11, 3, '2026-11-26', 249.99, 0)$$
);

-- instalments.sql
SELECT dojo.query_eq(
    'splits each total in three instalments that add up',
    'instalments.sql',
    $$VALUES (1, 10.00, 3.33, 3.33, 3.34), (2, 24.99, 8.33, 8.33, 8.33), (3, 25.00, 8.33, 8.33, 8.34),
             (4, 74.99, 25.00, 25.00, 24.99), (5, 100.00, 33.33, 33.33, 33.34), (6, 50.00, 16.67, 16.67, 16.66),
             (7, 99.99, 33.33, 33.33, 33.33), (8, 0.01, 0.00, 0.00, 0.01), (9, 12.35, 4.12, 4.12, 4.11)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'instalments of a large total still add up',
    'instalments.sql',
    $$VALUES (10, 1000.00, 333.33, 333.33, 333.34)$$,
    setup => $$DELETE FROM orders; INSERT INTO orders VALUES (10, 3, '2026-11-25', 1000.00, 0)$$
);

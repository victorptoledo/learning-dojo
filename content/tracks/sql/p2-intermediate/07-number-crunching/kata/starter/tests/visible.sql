-- Each test runs one of your files and compares its rows with the expected ones.
SELECT dojo.query_eq(
    'packs each order in boxes of 2,000 g',
    'boxes.sql',
    $$VALUES (1, 1, 500, 2), (2, 2, 0, 2), (3, 0, 1, 1), (4, 0, 0, 0), (5, 3, 100, 4),
             (6, 0, 1999, 1), (7, 1, 0, 1), (8, 0, 150, 1), (9, 1, 1999, 2)$$,
    ordered => true
);

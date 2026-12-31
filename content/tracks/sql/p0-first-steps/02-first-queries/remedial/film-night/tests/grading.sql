SELECT dojo.query_eq(
    'films to watch from the shortest, ties by title',
    'to_watch.sql',
    $$VALUES ('Signal Lost', 88), ('Deep Winter', 95), ('Two Left Feet', 95), ('Moon Garden', 131)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a film just watched leaves the list',
    'to_watch.sql',
    $$VALUES ('Deep Winter', 95), ('Two Left Feet', 95), ('Moon Garden', 131)$$,
    ordered => true,
    setup => $$UPDATE films SET seen = true WHERE id = 3$$
);

SELECT dojo.query_eq(
    'a weeknight film is a comedy or short',
    'weeknight.sql',
    $$VALUES ('Room for One', 'comedy'), ('Signal Lost', 'thriller'), ('Two Left Feet', 'comedy')$$,
    ordered => true
);

SELECT dojo.query_eq(
    '90 minutes is short and 91 is not',
    'weeknight.sql',
    $$VALUES ('A Short Walk', 'drama'), ('Room for One', 'comedy'), ('Signal Lost', 'thriller'),
             ('Two Left Feet', 'comedy')$$,
    ordered => true,
    setup => $$INSERT INTO films VALUES (7, 'A Short Walk', 'drama', 90, true), (8, 'A Long Walk', 'drama', 91, true)$$
);

SELECT dojo.query_eq(
    'a genre appears once',
    'genres_seen.sql',
    $$VALUES ('comedy'), ('drama'), ('western')$$,
    ordered => true,
    setup => $$INSERT INTO films VALUES (7, 'Dust', 'western', 100, true), (8, 'Rain', 'drama', 100, true)$$
);

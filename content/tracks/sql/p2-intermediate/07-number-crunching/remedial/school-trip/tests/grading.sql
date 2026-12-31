SELECT dojo.query_eq(
    'full buses and one more pupil',
    'buses.sql',
    $$VALUES ('Aquarium', 2, 0), ('Castle', 3, 39), ('Farm', 1, 39), ('Museum', 3, 39), ('Observatory', 0, 0)$$,
    ordered => true,
    setup => $$UPDATE trips SET pupils = 80 WHERE id = 1; UPDATE trips SET pupils = 81 WHERE id = 2;
               UPDATE trips SET pupils = 1 WHERE id = 3$$
);

SELECT dojo.query_eq(
    'the shares never add up to more than the cost',
    'shares.sql',
    $$VALUES ('Aquarium', 7.50, 0.00), ('Castle', 12.19, 0.21), ('Farm', 14.28, 0.04), ('Museum', 12.34, 0.45)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a share that would round up goes down',
    'shares.sql',
    $$VALUES ('Aquarium', 7.50, 0.00), ('Castle', 12.19, 0.21), ('Farm', 0.28, 0.04), ('Museum', 12.34, 0.45)$$,
    ordered => true,
    setup => $$UPDATE trips SET cost = 2.00 WHERE id = 3$$
);

SELECT dojo.query_eq(
    '49 km and 50 km are in different bands',
    'distance_bands.sql',
    $$VALUES (0, 2), (50, 2), (100, 1)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a long trip has its own band',
    'distance_bands.sql',
    $$VALUES (0, 3), (50, 2), (100, 1), (400, 1)$$,
    ordered => true,
    setup => $$INSERT INTO trips VALUES (6, 'Park', 5, 0, 10), (7, 'Coast', 5, 449, 10)$$
);

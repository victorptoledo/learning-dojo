SELECT dojo.query_eq(
    'nobody stays behind',
    'buses.sql',
    $$VALUES ('Aquarium', 1, 0), ('Castle', 2, 39), ('Farm', 1, 33), ('Museum', 3, 39), ('Observatory', 0, 0)$$,
    ordered => true
);

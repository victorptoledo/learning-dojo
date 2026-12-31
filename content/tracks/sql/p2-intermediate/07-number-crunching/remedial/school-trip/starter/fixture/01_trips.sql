-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE trips (
    id          integer PRIMARY KEY,
    place       text NOT NULL,
    pupils      integer NOT NULL CHECK (pupils >= 0),
    distance_km integer NOT NULL,
    cost        numeric(8, 2) NOT NULL
);

INSERT INTO trips (id, place, pupils, distance_km, cost) VALUES
    (1, 'Aquarium', 40, 12, 300.00),
    (2, 'Castle', 41, 50, 500.00),
    (3, 'Farm', 7, 49, 100.00),
    (4, 'Museum', 81, 130, 999.99),
    (5, 'Observatory', 0, 75, 60.00);

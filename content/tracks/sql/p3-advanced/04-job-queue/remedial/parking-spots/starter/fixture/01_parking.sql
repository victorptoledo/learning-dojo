-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE spots (
    id          integer PRIMARY KEY,
    level       integer NOT NULL,
    charger     boolean NOT NULL,
    plate       text,
    taken_until timestamptz,
    CHECK ((plate IS NULL) = (taken_until IS NULL))
);

INSERT INTO spots (id, level, charger, plate, taken_until) VALUES
    (1, 0, true, 'ZZ-99-ZZ', '2026-11-15 11:59+00'),
    (2, 0, false, NULL, NULL),
    (3, 2, true, NULL, NULL),
    (4, 1, true, 'CC-33-DD', '2026-11-15 12:30+00'),
    (5, 1, true, NULL, NULL),
    (6, 1, true, NULL, NULL),
    (7, 2, false, 'EE-55-FF', '2026-11-15 12:00+00');

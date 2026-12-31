-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE people (
    id         integer PRIMARY KEY,
    name       text NOT NULL,
    team       text NOT NULL,
    invited_by integer REFERENCES people (id)
);

CREATE TABLE steps (
    person_id integer NOT NULL REFERENCES people (id),
    day       date NOT NULL,
    steps     integer NOT NULL,
    PRIMARY KEY (person_id, day)
);

INSERT INTO people (id, name, team, invited_by) VALUES
    (1, 'Ada', 'red', NULL), (2, 'Bruno', 'red', 1), (3, 'Chen', 'red', 2),
    (4, 'Dora', 'blue', NULL), (5, 'Emil', 'blue', 1), (6, 'Fay', 'blue', 3);

INSERT INTO steps (person_id, day, steps) VALUES
    (1, '2026-11-01', 5000), (1, '2026-11-02', 8000), (1, '2026-11-04', 7000),
    (2, '2026-11-01', 9000), (2, '2026-11-02', 11000),
    (3, '2026-11-01', 4000),
    (4, '2026-11-01', 6000), (4, '2026-11-03', 6000),
    (5, '2026-11-02', 3000),
    (6, '2026-11-02', 10000);

-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE members (
    id   integer PRIMARY KEY,
    name text NOT NULL,
    city text NOT NULL
);

CREATE TABLE sessions (
    id      integer PRIMARY KEY,
    held_on date NOT NULL,
    pool    text NOT NULL
);

CREATE TABLE visits (
    member_id  integer NOT NULL REFERENCES members (id),
    session_id integer NOT NULL REFERENCES sessions (id),
    metres     integer CHECK (metres >= 0),
    PRIMARY KEY (member_id, session_id)
);

INSERT INTO members (id, name, city) VALUES
    (1, 'Ada', 'Porto'), (2, 'Bruno', 'Porto'), (3, 'Chen', 'Lisbon'),
    (4, 'Dora', 'Lisbon'), (5, 'Emil', 'Braga');

INSERT INTO sessions (id, held_on, pool) VALUES
    (1, '2026-10-05', 'North'), (2, '2026-10-07', 'South'),
    (3, '2026-10-12', 'North'), (4, '2026-10-14', 'Lido');

INSERT INTO visits (member_id, session_id, metres) VALUES
    (1, 1, 1000), (1, 2, 1500), (1, 3, NULL),
    (2, 1, 400), (2, 3, 625),
    (3, 2, NULL),
    (4, 2, 800), (4, 4, 200);

-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE shows (
    id          integer PRIMARY KEY,
    title       text NOT NULL,
    opens_on    date NOT NULL,
    replaced_by integer REFERENCES shows (id)
);

CREATE TABLE seats (
    show_id integer NOT NULL REFERENCES shows (id),
    seat    text NOT NULL,
    sold_at timestamptz,
    PRIMARY KEY (show_id, seat)
);

CREATE TABLE reviews (
    show_id integer NOT NULL REFERENCES shows (id),
    stars   integer NOT NULL CHECK (stars BETWEEN 1 AND 5)
);

INSERT INTO shows (id, title, opens_on, replaced_by) VALUES
    (1, 'Hamlet', '2026-10-01', 2), (2, 'Macbeth', '2026-10-02', NULL),
    (3, 'Tartuffe', '2026-11-05', NULL), (4, 'Medea', '2026-12-01', NULL);

INSERT INTO seats (show_id, seat, sold_at) VALUES
    (1, 'A1', '2026-10-31 23:59+00'), (1, 'A2', '2026-11-01 00:00+00'), (1, 'A3', NULL),
    (2, 'A1', '2026-11-30 00:00+00'), (2, 'A2', '2026-11-30 21:15+00'),
    (3, 'A1', '2026-12-01 00:00+00'), (3, 'A2', NULL);

INSERT INTO reviews (show_id, stars) VALUES (1, 5), (1, 4), (1, 4), (3, 2);

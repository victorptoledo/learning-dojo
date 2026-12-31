-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE passes (
    id     integer PRIMARY KEY,
    email  text NOT NULL,
    line   text NOT NULL,
    active boolean NOT NULL
);

CREATE TABLE closures (
    id     integer PRIMARY KEY,
    line   text NOT NULL,
    period tstzrange NOT NULL
);

INSERT INTO passes VALUES
    (1, 'Ada@example.com', 'north', true), (2, 'ada@example.com', 'north', false),
    (3, 'ada@example.com', 'south', true), (4, 'bruno@example.com', 'north', false);

-- One closure of 30 minutes every 2 hours.
INSERT INTO closures
SELECT i, 'north', tstzrange(TIMESTAMPTZ '2022-01-01 00:00+00' + i * INTERVAL '2 hours',
                             TIMESTAMPTZ '2022-01-01 00:30+00' + i * INTERVAL '2 hours')
FROM generate_series(1, 20000) AS i;

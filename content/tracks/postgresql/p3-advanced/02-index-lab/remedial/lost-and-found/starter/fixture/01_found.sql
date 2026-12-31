-- 100 000 generated rows, always the same. The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE found (
    id          bigint PRIMARY KEY,
    found_at    timestamptz NOT NULL,
    description text NOT NULL,
    locker      integer NOT NULL,
    returned    boolean NOT NULL
);

-- VACUUM marks pages as visible to all only when the commit is on disk, so wait for it here.
SET synchronous_commit = on;

-- One thing every 5 minutes. The last 500 are still in their lockers.
INSERT INTO found
SELECT i, TIMESTAMPTZ '2026-01-01 00:00+00' + i * INTERVAL '5 minutes',
       (ARRAY['Umbrella', 'Scarf', 'Phone', 'Bag'])[1 + i % 4] || ' ' || i, i % 500, i <= 99500
FROM generate_series(1, 100000) AS i;
VACUUM found;

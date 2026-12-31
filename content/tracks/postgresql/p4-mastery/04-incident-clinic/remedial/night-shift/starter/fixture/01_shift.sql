-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE parcels (
    id     smallserial PRIMARY KEY,
    street text NOT NULL
);
INSERT INTO parcels (street) VALUES ('Oak Street 1'), ('Elm Street 2');
SELECT setval('parcels_id_seq', 32766);

CREATE TABLE statements_snapshot (
    query    text PRIMARY KEY,
    calls    bigint NOT NULL,
    total_ms numeric NOT NULL,
    rows     bigint NOT NULL
);

INSERT INTO statements_snapshot VALUES
    ('SELECT ... FROM parcels WHERE street = $1', 90000, 45000, 90000),
    ('SELECT ... FROM report', 3, 30000, 12),
    ('UPDATE parcels SET street = $1 WHERE id = $2', 1000, 20000, 1000),
    ('SELECT 1', 500000, 5000, 500000);

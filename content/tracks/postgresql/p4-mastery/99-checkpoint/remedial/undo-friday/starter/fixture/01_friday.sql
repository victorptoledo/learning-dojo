-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE backups (label text PRIMARY KEY, finished_at timestamptz);
INSERT INTO backups VALUES
    ('thursday', '2026-12-03 02:40+00'), ('friday-night', '2026-12-04 02:41+00'),
    ('friday-noon', NULL), ('friday-evening', '2026-12-04 18:00+00');

CREATE TABLE replicas (name text PRIMARY KEY, sent_lsn pg_lsn, replay_lsn pg_lsn);
INSERT INTO replicas VALUES
    ('lisbon', '1/40000000', '1/40000000'), ('madrid', '1/40000000', '1/30000000'),
    ('paris', NULL, NULL), ('rome', '1/40000000', '0/F0000000');

CREATE TABLE members (
    id   integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL,
    city text NOT NULL
);
CREATE TABLE fees (
    id        integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    member_id integer NOT NULL REFERENCES members (id) ON DELETE CASCADE,
    amount    numeric(8, 2) NOT NULL
);
INSERT INTO members (name, city) VALUES ('Ada', 'Porto'), ('Bruno', 'Lisbon'), ('Chen', 'Porto'), ('Dora', 'Braga');
INSERT INTO fees (member_id, amount) VALUES (1, 10), (2, 20), (3, 30), (1, 15), (4, 40);

CREATE SCHEMA restored;
CREATE TABLE restored.members AS SELECT * FROM members;
CREATE TABLE restored.fees AS SELECT * FROM fees;

DELETE FROM members WHERE city = 'Porto';
-- Since then: Bruno moved, Dora's fee was cancelled and Emil joined.
UPDATE members SET city = 'Faro' WHERE id = 2;
DELETE FROM fees WHERE id = 5;
INSERT INTO members (name, city) VALUES ('Emil', 'Porto');

CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX found_description ON found USING gin (description gin_trgm_ops);

CREATE UNIQUE INDEX found_locker ON found (locker) WHERE NOT returned;

CREATE INDEX found_locker_history ON found (locker) INCLUDE (description);

CREATE INDEX found_at_brin ON found USING brin (found_at);

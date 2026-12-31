-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE clicks (id bigint PRIMARY KEY, at timestamptz NOT NULL) WITH (fillfactor = 90);
CREATE TABLE archive (id bigint PRIMARY KEY, line text NOT NULL);

CREATE TABLE table_stats (
    relname text PRIMARY KEY,
    live    bigint NOT NULL,
    dead    bigint NOT NULL
);

INSERT INTO table_stats VALUES
    ('clicks', 700, 300), ('archive', 5000, 0), ('orders', 800, 200), ('sessions', 1, 2);

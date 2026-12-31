-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE items (
    id   integer PRIMARY KEY,
    name text NOT NULL,
    tags text[] NOT NULL DEFAULT '{}'
);

CREATE TABLE loans (
    id       integer PRIMARY KEY,
    item_id  integer NOT NULL REFERENCES items (id),
    borrower text NOT NULL,
    period   daterange NOT NULL
);

INSERT INTO items VALUES
    (1, 'Kayak', '{water,summer}'), (2, 'Canoe', '{water}'), (3, 'Tent', '{camping,summer}'), (4, 'Raft', '{water}');

INSERT INTO loans VALUES
    (1, 1, 'Ada', '[2026-07-01,2026-07-10)'),
    (2, 1, 'Bruno', '[2026-07-13,2026-07-15)'),
    (3, 2, 'Chen', '[2026-07-12,2026-07-20)'),
    (4, 3, 'Ada', '[2026-07-05,2026-07-06)');

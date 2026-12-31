-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE printers (
    id    integer PRIMARY KEY,
    name  text NOT NULL,
    paper integer NOT NULL
);

INSERT INTO printers VALUES (1, 'Lobby', 100), (2, 'Lab', 20);

-- The tables belong to the test user. The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE books (
    id    integer PRIMARY KEY,
    title text NOT NULL,
    shelf text NOT NULL
);

CREATE TABLE readers (
    id    integer PRIMARY KEY,
    name  text NOT NULL,
    phone text NOT NULL
);

INSERT INTO books VALUES (1, 'Emma', 'A1'), (2, 'Dune', 'B2');
INSERT INTO readers VALUES (1, 'Ada', '555-0101'), (2, 'Bruno', '555-0102');

CREATE ROLE volunteer LOGIN;
GRANT DELETE ON books TO volunteer;
GRANT SELECT ON readers TO PUBLIC;

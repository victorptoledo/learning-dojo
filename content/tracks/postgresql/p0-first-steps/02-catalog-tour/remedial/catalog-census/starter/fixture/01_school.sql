-- The tests load this file into a fresh PostgreSQL 19.
CREATE SCHEMA school;

CREATE TABLE school.pupils (
    id        integer PRIMARY KEY,
    name      text NOT NULL,
    nickname  text,
    born_on   date
);
ALTER TABLE school.pupils DROP COLUMN nickname;

CREATE TABLE school.marks (
    pupil_id integer NOT NULL REFERENCES school.pupils (id),
    subject  text NOT NULL,
    mark     integer NOT NULL,
    given_on date NOT NULL
);

CREATE TABLE school.import_lines (line text);

CREATE TABLE school.rooms (
    id   integer PRIMARY KEY,
    name text NOT NULL UNIQUE
);

INSERT INTO school.pupils (id, name) SELECT i, 'Pupil ' || i FROM generate_series(1, 200) AS i;
INSERT INTO school.marks
SELECT 1 + i % 200, 'maths', i % 20, DATE '2026-01-01' + i % 100 FROM generate_series(1, 20000) AS i;
CREATE INDEX marks_pupil ON school.marks (pupil_id, subject, given_on, mark);
CREATE INDEX marks_day ON school.marks (given_on);

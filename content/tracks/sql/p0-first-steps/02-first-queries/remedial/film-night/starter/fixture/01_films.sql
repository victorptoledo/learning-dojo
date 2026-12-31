-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE films (
    id      integer PRIMARY KEY,
    title   text NOT NULL,
    genre   text NOT NULL,
    minutes integer NOT NULL,
    seen    boolean NOT NULL
);

INSERT INTO films (id, title, genre, minutes, seen) VALUES
    (1, 'The Paper Boat', 'drama', 112, true),
    (2, 'Two Left Feet', 'comedy', 95, false),
    (3, 'Signal Lost', 'thriller', 88, false),
    (4, 'Moon Garden', 'drama', 131, false),
    (5, 'Room for One', 'comedy', 90, true),
    (6, 'Deep Winter', 'thriller', 95, false);

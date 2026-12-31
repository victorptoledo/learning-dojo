-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE dishes (
    id   integer PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE guests (
    id       integer PRIMARY KEY,
    name     text NOT NULL,
    dish_ids text NOT NULL
);

CREATE TABLE visits (
    guest_id integer NOT NULL REFERENCES guests (id),
    came_on  date NOT NULL
);

CREATE TABLE invoices (
    guest_id integer NOT NULL REFERENCES guests (id),
    month    date NOT NULL,
    amount   numeric(8, 2) NOT NULL,
    UNIQUE (guest_id, month)
);

INSERT INTO dishes VALUES (1, 'soup'), (2, 'salad'), (3, 'pie');
INSERT INTO guests VALUES
    (1, 'Ada O''Hara', '2, 3'), (2, 'Bruno', ' 3,,1 '), (3, 'Chen 100%', '1,1,9'), (4, 'dora_o', '');
INSERT INTO visits VALUES
    (1, '2026-10-31'), (1, '2026-11-01'), (1, '2026-11-30'), (2, '2026-11-15'), (3, '2026-12-01');
INSERT INTO invoices VALUES (1, '2026-10-01', 5.00);

-- Never do this: the term becomes part of the statement.
CREATE FUNCTION find_guests(term text) RETURNS TABLE (id integer, name text)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    RETURN QUERY EXECUTE 'SELECT g.id, g.name FROM guests AS g WHERE g.name ILIKE ''%' || term || '%'' ORDER BY g.id';
END
$$;

CREATE TABLE choices (
    guest_id integer NOT NULL REFERENCES guests (id),
    dish_id  integer NOT NULL REFERENCES dishes (id),
    PRIMARY KEY (guest_id, dish_id)
);

INSERT INTO choices (guest_id, dish_id)
SELECT DISTINCT g.id, d.id
FROM guests AS g
CROSS JOIN LATERAL string_to_table(g.dish_ids, ',') AS piece
JOIN dishes AS d ON d.id::text = trim(piece);

ALTER TABLE guests DROP COLUMN dish_ids;

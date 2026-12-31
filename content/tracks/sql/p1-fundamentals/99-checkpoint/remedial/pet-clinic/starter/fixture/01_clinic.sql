-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE owners (
    id   integer PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE pets (
    id       integer PRIMARY KEY,
    owner_id integer NOT NULL REFERENCES owners (id),
    name     text NOT NULL,
    species  text NOT NULL
);

CREATE TABLE visits (
    id      integer PRIMARY KEY,
    pet_id  integer NOT NULL REFERENCES pets (id),
    seen_on date NOT NULL,
    price   numeric(8, 2) NOT NULL,
    paid_on date
);

CREATE TABLE reminders (
    owner_id integer PRIMARY KEY REFERENCES owners (id),
    amount   numeric(8, 2) NOT NULL
);

INSERT INTO owners (id, name) VALUES (1, 'Ada'), (2, 'Bruno'), (3, 'Chen'), (4, 'Dora');

INSERT INTO pets (id, owner_id, name, species) VALUES
    (1, 1, 'Pixel', 'cat'), (2, 2, 'Rex', 'dog'), (3, 2, 'Mimi', 'cat'), (4, 3, 'Kiwi', 'parrot');

INSERT INTO visits (id, pet_id, seen_on, price, paid_on) VALUES
    (1, 1, '2026-08-01', 40.00, '2026-08-01'),
    (2, 1, '2026-10-16', 25.50, NULL),
    (3, 2, '2026-09-10', 60.00, NULL),
    (4, 2, '2026-11-10', 15.00, NULL),
    (5, 2, '2026-07-02', 30.00, '2026-07-20'),
    (6, 3, '2026-10-01', 12.50, NULL);

INSERT INTO reminders (owner_id, amount) VALUES (2, 10.00);

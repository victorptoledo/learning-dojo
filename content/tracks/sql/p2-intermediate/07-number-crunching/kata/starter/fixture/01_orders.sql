CREATE TABLE customers (
    id   integer PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE orders (
    id          integer PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES customers,
    placed_on   date NOT NULL,
    total       numeric(10, 2) NOT NULL CHECK (total >= 0),
    weight_g    integer NOT NULL CHECK (weight_g >= 0)
);

INSERT INTO customers VALUES (1, 'Ada Lovelace'), (2, 'Grace Hopper'), (3, 'Alan Turing'), (4, 'Linus Torvalds');

INSERT INTO orders VALUES
    (1, 1, '2026-11-02', 10.00, 2500),
    (2, 1, '2026-11-03', 24.99, 4000),
    (3, 1, '2026-11-05', 25.00, 1),
    (4, 1, '2026-11-09', 74.99, 0),
    (5, 2, '2026-11-10', 100.00, 6100),
    (6, 2, '2026-11-12', 50.00, 1999),
    (7, 3, '2026-11-15', 99.99, 2000),
    (8, 1, '2026-11-20', 0.01, 150),
    (9, 2, '2026-11-21', 12.35, 3999);

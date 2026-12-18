-- A small shop. The tables belong to the test user, a superuser, as they would belong to the
-- migration user in production.
CREATE TABLE customers (
    id         integer PRIMARY KEY,
    name       text NOT NULL,
    email      text NOT NULL,
    card_last4 char(4)
);

CREATE TABLE orders (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES customers,
    total       numeric(10, 2) NOT NULL,
    status      text NOT NULL DEFAULT 'new'
);

CREATE TABLE audit_log (
    id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    at     timestamptz NOT NULL DEFAULT now(),
    actor  text NOT NULL DEFAULT current_user,
    action text NOT NULL
);

INSERT INTO customers VALUES
    (1, 'Ada Lovelace', 'ada@example.com', '4242'),
    (2, 'Grace Hopper', 'grace@example.com', '1881'),
    (3, 'Alan Turing', 'alan@example.com', NULL);

INSERT INTO orders (customer_id, total, status) VALUES
    (1, 42.50, 'paid'), (1, 10.00, 'new'), (2, 99.90, 'paid'), (3, 5.00, 'cancelled');

INSERT INTO audit_log (action) VALUES ('shop opened');

-- What the first week left behind: everybody may read the customers, and the intern was
-- given the support role.
GRANT SELECT ON customers TO PUBLIC;
CREATE ROLE support NOLOGIN;
CREATE ROLE intern LOGIN;
GRANT support TO intern;

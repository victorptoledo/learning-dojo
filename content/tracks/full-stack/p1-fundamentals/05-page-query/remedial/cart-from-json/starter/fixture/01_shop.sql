CREATE TABLE products (
    sku         text PRIMARY KEY,
    name        text NOT NULL,
    price_cents integer NOT NULL CHECK (price_cents > 0),
    stock       integer NOT NULL CHECK (stock >= 0)
);

INSERT INTO products VALUES
    ('TEA', 'Green tea', 450, 20),
    ('CUP', 'Blue cup', 1200, 3),
    ('POT', 'Iron pot', 5900, 0),
    ('HONEY', 'Honey', 700, 5);

CREATE TABLE request (body jsonb NOT NULL);

INSERT INTO request VALUES
    ('{"cart": [{"sku": "TEA", "quantity": 2, "price": 1}, {"sku": "CUP", "quantity": 1}]}');

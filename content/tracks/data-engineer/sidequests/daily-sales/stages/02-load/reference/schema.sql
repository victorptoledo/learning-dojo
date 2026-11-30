-- The landing table takes a clean file as it is; sales holds one row per order.
CREATE TABLE staging_orders (
    order_id   text,
    sale_date  date,
    store      text,
    product    text,
    quantity   integer,
    unit_price numeric(10, 2)
);

CREATE TABLE sales (
    order_id   text PRIMARY KEY,
    sale_date  date NOT NULL,
    store      text NOT NULL,
    product    text NOT NULL,
    quantity   integer NOT NULL CHECK (quantity >= 1),
    unit_price numeric(10, 2) NOT NULL CHECK (unit_price > 0)
);

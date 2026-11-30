The clean files now go into PostgreSQL. Write two files at the top of the folder.

## `schema.sql`

| Table | Column | Rule |
|---|---|---|
| `staging_orders` | `order_id`, `sale_date`, `store`, `product`, `quantity`, `unit_price` | exactly the columns of `orders.csv`, in that order, so `COPY ... WITH (FORMAT csv, HEADER true)` fills it: `sale_date` a `date`, `quantity` an integer, `unit_price` a `numeric` with 2 decimals, the rest text. No keys: a landing table takes the file as it is |
| `sales` | `order_id` | text, primary key |
| | `sale_date` | `date`, required |
| | `store`, `product` | text, required |
| | `quantity` | integer, required, at least 1 |
| | `unit_price` | `numeric(10,2)`, required, above 0 |

## `load.sql`

The tests copy one clean file into `staging_orders` (the way
`\copy staging_orders FROM 'out/orders.csv' WITH (FORMAT csv, HEADER true)` would), then run
`load.sql`. It moves the staged orders into `sales` and leaves `staging_orders` empty.

A file is a **whole day** of a store chain, and stores re-send a day when they fix their till.
So the load replaces, it does not add:

- every day present in staging is replaced in `sales` by exactly the staged rows of that day:
  an order the corrected file no longer has disappears, a changed order takes its new values;
- days not in staging are not touched;
- running the load again with the same file changes nothing, and with nothing staged it
  changes nothing either;
- an order that moved to another day in the corrected file is not duplicated (`order_id` is
  still unique).

> [!TIP]
> Delete first, then insert: `DELETE FROM sales WHERE sale_date IN (SELECT sale_date FROM
> staging_orders) OR order_id IN (...)`, then `INSERT INTO sales SELECT ... FROM
> staging_orders`, then empty the staging table. The dojo runs the file in one transaction,
> so nobody sees the day half loaded; in production you would wrap it in `BEGIN`/`COMMIT`.

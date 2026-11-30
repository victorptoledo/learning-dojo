The owners read three reports every morning. Each is one query in its own file, over `sales`.
The tests load files through your `load.sql` first, and load corrections too, so the answers
must follow the data.

## `daily_summary.sql`

One row per day and store that sold something, ordered by `sale_date`, then `store`:

| Column | Meaning |
|---|---|
| `sale_date`, `store` | the day and the store |
| `orders` | how many orders |
| `units` | the sum of `quantity` |
| `revenue` | the sum of `quantity * unit_price` |

## `product_ranking.sql`

One row per product over every day loaded, the best first (by `revenue` descending, then by
`product` ascending when two products earn the same):

| Column | Meaning |
|---|---|
| `product` | the product |
| `units`, `revenue` | as above, over all days |
| `share` | the product's percentage of all revenue, rounded to one decimal (`32.5`) |

## `missing_files.sql`

A store that sent no orders on a day usually means a file that never arrived, not a quiet
day. List every `(sale_date, store)` with no sales, where the days run from the first to the
last `sale_date` in `sales` (every day in between, even one where nobody sold) and the stores
are those that appear anywhere in `sales`. Columns `sale_date`, `store`, ordered by both. With
no sales at all it returns no rows.

> [!TIP]
> `generate_series(min_day, max_day, interval '1 day')::date` lists the days; a
> `CROSS JOIN` with the distinct stores gives every pair, and `NOT EXISTS` keeps the ones
> without a sale. For the share, the total can come from a scalar subquery.

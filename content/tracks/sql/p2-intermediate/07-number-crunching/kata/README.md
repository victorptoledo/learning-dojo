# Number Crunching

A shop's back office needs four numbers that each go wrong in a classic way: integer
division, rounding the wrong way, or instalments that do not add up to the total.
`fixture/01_orders.sql` builds `customers (id, name)` and `orders (id, customer_id, placed_on,
total numeric(10, 2), weight_g integer)`.

| File | Columns | Task |
| --- | --- | --- |
| `pages.sql` | `name`, `orders`, `pages` | The order history shows **3 orders per page**: how many pages each customer's history fills. Every customer appears, one with no orders has 0 pages. By name. |
| `boxes.sql` | `id`, `full_boxes`, `rest_g`, `boxes` | Each order is packed in boxes of at most **2,000 g**: how many boxes are completely full, the grams left over for a last box, and how many boxes in all. An order that weighs nothing needs no box. By id. |
| `price_bands.sql` | `band`, `orders` | The orders per price band of **25**: band 0 is 0.00 to 24.99, band 25 is 25.00 to 49.99, and so on. Only bands with orders appear. By band. |
| `instalments.sql` | `id`, `total`, `first`, `second`, `last` | Each total paid in **three instalments**: the first two are a third of the total rounded to cents, and the last is what remains, so the three always add up to the total. By id. |

`pages`, `boxes` and `band` are whole numbers; `first`, `second` and `last` have two decimals.
Both columns of integers and of `numeric` compare by value, so `2` and `2.0` are the same.

Watch out for:

- `count(*) / 3` and `weight_g / 2000` are **integer divisions**: the fraction is dropped.
  Sometimes that is exactly what you want, sometimes not.
- `round(24.99 / 25)` is `1`, which would put 24.99 in band 25.
- A third of 10.00 is 3.333...: three rounded thirds add up to 9.99.

Try your queries with `docker run -it --rm --network none -v "${PWD}:/work" dojo-sql play`.

There are 9 tests: 1 in `tests/visible.sql` and 8 hidden ones.

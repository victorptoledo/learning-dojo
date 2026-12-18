# Order Store

Write `store.go`: a small repository over `database/sql`. The tests give it a fake in-memory
driver (`fakedb_test.go`) that understands **exactly** these statements, with `$n` placeholders:

```sql
SELECT id, customer, status, note FROM orders WHERE id = $1
SELECT id, customer, status, note FROM orders WHERE status IN ($1, $2, ...) ORDER BY id
INSERT INTO orders (customer, status, note) VALUES ($1, 'new', $2) RETURNING id
INSERT INTO order_items (order_id, sku, qty) VALUES ($1, $2, $3)
```

`orders.note` is **nullable**; the other columns are not.

## What to write

- `New(db, opts ...Option)`: apply the options **in order** over the default timeout
  (`DefaultTimeout`, 2 seconds); `WithTimeout(d)` is given as an option to write. This is the
  functional options pattern.
- Every method runs its statements under `context.WithTimeout(ctx, s.timeout)`.
- `Get(ctx, id)`: one order. A `NULL` note becomes `""` (scan into `sql.NullString`). When there is
  no row, return an error that wraps `ErrNotFound` (`errors.Is`) and names the id.
- `ByStatus(ctx, statuses...)`: the orders whose status is any of `statuses`, ordered by id, with
  **one placeholder per status** (`$1, $2, $3`) and the statuses passed as arguments, never pasted
  into the SQL. Without statuses, return nothing and run no statement. Close the rows and check
  `rows.Err()`.
- `Place(ctx, customer, note, items...)`: in **one transaction**, insert the order (an empty note
  is stored as `NULL`), read its id from `RETURNING id`, insert each item, and commit. If any
  statement fails, roll back and return an error that wraps the database's error and names the
  failing item's SKU. Without items, return `ErrEmptyOrder` without touching the database.

The fake checks that every result set is closed and that no transaction is left open.

There are 2 tests in `store_test.go` and 9 hidden ones, run with the race detector, `go vet` and
`gofmt`.

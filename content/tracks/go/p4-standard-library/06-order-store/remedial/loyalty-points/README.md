# Loyalty Points

Practice for *Order Store*. Write three methods in `points.go` over `database/sql`. The tests give
them a small in-memory driver (`fakedb_test.go`) that understands **exactly** these statements:

```sql
SELECT id, name, points FROM members WHERE id = $1
SELECT id, name, points FROM members WHERE points >= $1 ORDER BY id
UPDATE members SET points = points + $1 WHERE id = $2
```

| Method | Does |
| --- | --- |
| `Get(ctx, id)` | One member. Without a row, an error that wraps `ErrNotFound` and names the id (`sql.ErrNoRows` stays inside the package) |
| `Richest(ctx, atLeast)` | The members with `atLeast` points or more. Close the rows, and return `rows.Err()` when the reading stops early |
| `Move(ctx, from, to, points)` | In **one transaction**, takes the points from one member and then gives them to the other. An `UPDATE` that changes no row means that the member does not exist: return an error that wraps `ErrNotFound`. On any failure roll back, so nothing changes, and wrap the database's error (it refuses a negative balance) |

Pass `ctx` to every statement. The fake checks that every result set is closed and that no
transaction is left open.

> [!TIP]
> `defer tx.Rollback()` right after `BeginTx` covers every early return. After a `Commit` it does
> nothing.

Tools: `QueryRowContext(...).Scan`, `QueryContext`, `rows.Next`, `BeginTx`, `tx.ExecContext`,
`result.RowsAffected`, `errors.Is`, `%w`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

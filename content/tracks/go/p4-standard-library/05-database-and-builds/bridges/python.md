---
from: python
status: draft
concept: "database/sql, varargs and builds"
from_way: "DB-API drivers (psycopg), cursors, *args and **kwargs, keyword arguments with defaults."
native_way: "database/sql over a driver, Scan into typed variables, ...T parameters and functional options for optional settings."
sensei_tip: "Go has no keyword arguments: functional options are how libraries offer optional, named settings that Python would take as kwargs."
---

| Python | Go |
| --- | --- |
| `conn.cursor().execute(sql, params)` | `db.QueryContext(ctx, sql, args...)` |
| `None` from a row | `sql.NullString`, `sql.Null[T]` |
| `with conn:` transaction | `BeginTx`, `Commit`, deferred `Rollback` |
| `def f(*args)` | `func f(args ...T)` |
| `f(*xs)` | `f(xs...)` |
| `f(timeout=3)` | `New(WithTimeout(3 * time.Second))` |

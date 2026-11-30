Write `Replica.apply(events) -> Applied(applied, skipped)`.

The replica table, created by the constructor when it is not there yet:

```sql
customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT, _lsn INTEGER NOT NULL)
```

A change event:

```json
{"lsn": 42, "op": "u", "key": {"id": 7}, "after": {"id": 7, "name": "Ana", "email": null, "city": "Faro"}}
```

| `op` | Meaning | Effect |
|---|---|---|
| `c` | created | insert or replace the row with `after` |
| `r` | read by a snapshot | the same as `c` |
| `u` | updated | the same as `c` (the stream is at-least-once: an update may arrive for a row you never saw) |
| `d` | deleted (no `after`) | delete the row, if any |

**The newest LSN wins, per key.** A change whose `lsn` is not higher than the last change
applied to that `id` is **skipped**: a duplicate, or an old event arriving late. That includes
deletes: remember the LSN of a deleted id (and across restarts, in the same database), or an
old update delivered after the delete brings the row back. `_lsn` holds the LSN of the row's
last change. A column missing from `after` is `NULL`; `id` in `after` is ignored.

**A batch is all or nothing.** Check every event first; the first problem is a `ValueError`
`event N: PROBLEM` (`N` counts from 1) and nothing of the batch is applied:

| Problem | Text |
|---|---|
| not a dict | `not an object` |
| `lsn` missing, not an `int`, or below 1 | `lsn must be a positive integer` |
| `op` not one of the four | `unknown op 'X'` (the `repr` of the value) |
| `key` not a dict with an `int` `id` | `missing key` |
| no `after` dict on `c`, `r` or `u` | `missing after` |
| a column of `after` that the table does not have | `unknown column NAME` |

Then apply the whole batch in one SQLite transaction (`BEGIN` … `COMMIT`).

> [!TIP]
> `sqlite3.connect(path, isolation_level=None)` leaves transactions to you: execute `BEGIN`,
> `COMMIT` and `ROLLBACK` yourself.

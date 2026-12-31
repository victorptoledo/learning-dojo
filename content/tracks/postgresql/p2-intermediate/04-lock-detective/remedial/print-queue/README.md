# Print Queue

Practice for *Lock Detective*. `fixture/01_printers.sql` creates `printers (id, name, paper)`. The hidden
tests open real other sessions that hold and wait for locks; each one has an `application_name`.

| File | Kind | Task |
| --- | --- | --- |
| `waiting.sql` | query | The sessions that wait for a **lock**: `application_name` and `blockers` (how many sessions block it), by `application_name`. No row when nobody waits |
| `one_at_a_time.sql` | query | Return one boolean, `mine`: true when this transaction could take the advisory lock of the printer with number **7**, false when somebody holds it. Never wait; the lock ends with the transaction |
| `add_column.sql` | statements | Add `location text` to `printers`, but give up after **1 second** when the lock is not free (the error is SQLSTATE `55P03`). The limit must hold for this transaction only |

Tools: `pg_stat_activity`, `pg_blocking_pids(pid)`, `cardinality(array)`,
`pg_try_advisory_xact_lock(key)`, `SET LOCAL lock_timeout = '1s'`.

Why a limit? An `ALTER TABLE` that waits stands first in the queue, and every new `SELECT` on the table
waits behind it.

To see it yourself, run `play` and open a second session from another terminal with
`docker exec -it <container> psql -d dojo`. In one: `BEGIN; UPDATE printers SET paper = 0;`. In the other: the
same `UPDATE`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

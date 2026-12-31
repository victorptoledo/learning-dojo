# Night Shift

Practice for *Incident Clinic*. `fixture/01_shift.sql` creates `parcels` (with a `smallserial` key close to its
limit of 32,767) and `statements_snapshot (query, calls, total_ms, rows)`, saved from `pg_stat_statements`.

| File | Kind | Ticket |
| --- | --- | --- |
| `left_open.sql` | query | "Who forgot to commit?" The **other** sessions that are `idle in transaction`: `application_name`, by name |
| `slow_share.sql` | query | "What do we tune first?" Every statement with **at least 25%** of all the time: `query`, `percent` (1 decimal), `ms_per_call` (2 decimals), highest share first |
| `widen.sql` | statements | "Parcels stop at 32,767." Make sure new parcels keep getting ids after that, and lose no row |

- `pg_stat_activity` has `state`, `pid` and `backend_type`; `pg_backend_pid()` is your own session. An open
  transaction that does nothing still keeps `VACUUM` from removing dead rows.
- The share needs the total of **all** statements, also of the ones you leave out: `sum(total_ms) OVER ()` in a
  CTE, then filter.
- A `smallserial` column is a `smallint` column **and** a sequence whose own type is `smallint`. Widen both, to
  `bigint`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

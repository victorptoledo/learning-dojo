The contract says events are kept for a fixed number of months. With partitions, retention is
a `DROP TABLE`, not a `DELETE`.

`retention.sql`:

- `archive_log (partition text PRIMARY KEY, rows bigint NOT NULL, dropped_at timestamptz NOT NULL DEFAULT now())`.
- `drop_partitions_before(cutoff date) RETURNS SETOF text`: for every monthly partition
  (`events_YYYY_MM`) that **ends** on or before `cutoff`, oldest first, count its rows,
  `DETACH` it from `events`, `DROP` it, log it in `archive_log`, and return its name. The default
  partition is never dropped. A `cutoff` that is not the first day of a month raises SQLSTATE
  `22023`: retention works in whole months.

`tenant_index.sql`: one `CREATE INDEX` on the **parent** `events`, on `(tenant_id, created_at)`,
for the dashboard's "this tenant's events this month". PostgreSQL creates a matching index on
every partition, and on every partition created later by `ensure_partitions`. The tests check
both, and that one tenant's month is read with an index scan of one partition.

Why detach before dropping? On a busy server, `ALTER TABLE ... DETACH PARTITION ... CONCURRENTLY`
(outside a transaction) avoids blocking queries on the parent; here, in the test's transaction,
the plain form is enough.

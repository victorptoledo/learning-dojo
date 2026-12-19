`events` (in `fixture/01_events.sql`) holds 240,000 rows from January to June 2026. Deleting a
month means a long `DELETE`, a vacuum, and bloat. Partitioned by month, a month is a table you
can drop. Write `partitions.sql`, the statements that convert it:

1. Rename the old table, and create `events` again with the same columns,
   `PARTITION BY RANGE (created_at)`. The primary key must include the partition key:
   `PRIMARY KEY (id, created_at)`.
2. A **default** partition, `events_default`, for rows no monthly partition takes.
3. `ensure_partitions(since date, through date) RETURNS integer`, a PL/pgSQL function that
   creates `events_YYYY_MM` for every month from the month of `since` to the month of
   `through`, `FOR VALUES FROM (first day) TO (first day of the next month)` as `timestamptz`,
   skips the ones that exist, and returns how many it created. `through` before `since` raises
   SQLSTATE `22023`. Call it for January to June.
4. Copy every row, drop the old table, and keep ids coming: the old identity's sequence goes
   with the old table, so give `id` a default from a new sequence set past the largest id.

The tests check the partitions and their bounds, the row count and totals, the primary key,
the next id, that a one-month query reads one partition only (**partition pruning**, seen in
its plan), and that a row of a month without a partition lands in the default one.

In production you would run the same file in one transaction, during a quiet hour: think about
how long `events` stays locked, and what tools like `pg_partman` do differently.

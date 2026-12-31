# Hot Counter

Practice for *Vacuum Clinic*. A site counts page views. `fixture/01_views.sql` creates two old tables,
`clicks` and `archive`.

| File | Kind | Task |
| --- | --- | --- |
| `counters.sql` | statements | Create `counters (page_id bigint primary key, views bigint, updated_at timestamptz)`, all `NOT NULL`. Every view updates `views` and `updated_at`, so those updates must be **HOT**: leave free space in each page with a `fillfactor` of 50 to 80, and index neither column |
| `autovacuum.sql` | statements | `clicks`: vacuum after **500** dead rows plus **2%** of the table. `archive` never changes: turn its autovacuum **off** |
| `dead_share.sql` | query | From `table_stats` (`relname`, `live`, `dead`, exported last night): the tables where dead rows are **more than 20%** of all rows: `relname`, `dead_percent` (1 decimal), highest first, then name. A table with no rows at all must not break the query |

An `UPDATE` writes a new row version. When no indexed column changes **and** the new version fits on the same
page, PostgreSQL does not touch the indexes: that is a heap-only tuple (HOT) update.

Tools: `CREATE TABLE ... WITH (fillfactor = 70)`, `ALTER TABLE clicks SET (autovacuum_vacuum_threshold = ...,
autovacuum_vacuum_scale_factor = ...)`, `autovacuum_enabled`, `nullif(x, 0)`.

In `play`, after some updates inside `BEGIN;`, look at `n_tup_hot_upd` in `pg_stat_xact_user_tables`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

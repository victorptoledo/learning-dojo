Last night the read traffic on the standbys went stale. `fixture/02_replication.sql` holds what
the monitoring agent saved every minute from 02:00 to 02:10: `primary_samples` (the primary's
`pg_current_wal_lsn()`) and `replication_samples` (the rows of `pg_stat_replication`, one per
connected standby).

The **replay lag** of a standby at a sample is how many bytes of WAL the primary had written
that the standby had not replayed yet: `pg_wal_lsn_diff(current_lsn, replay_lsn)`.

`replica_status.sql`: one row per standby seen in any sample, at the **last** sample:
`application_name`, `lag_bytes`, `lag` (`pg_size_pretty(lag_bytes)`) and `status`:

| Status | When |
| --- | --- |
| `disconnected` | no row at the last sample (`lag_bytes` and `lag` are NULL) |
| `stalled` | its `replay_lsn` did not move since its previous sample while it is behind: replay is blocked, often by a long query on the standby |
| `lagging` | more than 16 MB behind |
| `ok` | otherwise |

Order them by urgency: stalled, disconnected, lagging, ok; then by lag, largest first, then by
name.

`lag_history.sql`: one row per standby and sample, in that order: `application_name`,
`captured_at`, `lag_bytes`, `lag_change` (bytes since that standby's previous sample, NULL for
its first) and `replay_bytes_per_second` (how much it replayed since its previous sample, per
second, rounded; NULL for its first). Window functions (`lag() OVER (PARTITION BY ... ORDER BY ...)`)
do it in one pass.

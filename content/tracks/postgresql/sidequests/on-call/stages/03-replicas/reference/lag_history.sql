-- How each standby's replay lag moved, minute by minute: the lag, its change since the
-- previous sample, and how fast the standby replayed WAL over that minute.
SELECT r.application_name,
       r.captured_at,
       pg_wal_lsn_diff(p.current_lsn, r.replay_lsn) AS lag_bytes,
       pg_wal_lsn_diff(p.current_lsn, r.replay_lsn)
         - lag(pg_wal_lsn_diff(p.current_lsn, r.replay_lsn)) OVER w AS lag_change,
       round(pg_wal_lsn_diff(r.replay_lsn, lag(r.replay_lsn) OVER w)
             / extract(epoch FROM r.captured_at - lag(r.captured_at) OVER w)) AS replay_bytes_per_second
FROM replication_samples AS r
JOIN primary_samples AS p USING (captured_at)
WINDOW w AS (PARTITION BY r.application_name ORDER BY r.captured_at)
ORDER BY r.application_name, r.captured_at

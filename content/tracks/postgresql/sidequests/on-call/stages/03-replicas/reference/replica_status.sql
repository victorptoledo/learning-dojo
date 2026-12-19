-- The state of every standby seen tonight, at the last sample.
WITH last AS (
    SELECT max(captured_at) AS at FROM primary_samples
),
latest AS (
    SELECT r.application_name, r.replay_lsn, pg_wal_lsn_diff(p.current_lsn, r.replay_lsn) AS lag_bytes,
           lag(r.replay_lsn) OVER (PARTITION BY r.application_name ORDER BY r.captured_at) AS previous_replay,
           r.captured_at
    FROM replication_samples AS r
    JOIN primary_samples AS p USING (captured_at)
),
names AS (
    SELECT DISTINCT application_name FROM replication_samples
)
SELECT n.application_name,
       l.lag_bytes,
       pg_size_pretty(l.lag_bytes) AS lag,
       CASE
           WHEN l.application_name IS NULL THEN 'disconnected'
           WHEN l.replay_lsn = l.previous_replay AND l.lag_bytes > 0 THEN 'stalled'
           WHEN l.lag_bytes > 16777216 THEN 'lagging'
           ELSE 'ok'
       END AS status
FROM names AS n
LEFT JOIN latest AS l ON l.application_name = n.application_name AND l.captured_at = (SELECT at FROM last)
ORDER BY CASE
             WHEN l.application_name IS NULL THEN 1
             WHEN l.replay_lsn = l.previous_replay AND l.lag_bytes > 0 THEN 0
             WHEN l.lag_bytes > 16777216 THEN 2
             ELSE 3
         END,
         l.lag_bytes DESC NULLS LAST, n.application_name

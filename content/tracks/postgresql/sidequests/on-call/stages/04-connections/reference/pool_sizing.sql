-- How many server connections each application really needs, from how many of its sessions
-- were active at each sample, counting the samples where none were.
WITH apps AS (
    SELECT DISTINCT application_name FROM activity_samples
),
samples AS (
    SELECT DISTINCT captured_at FROM activity_samples
),
active AS (
    SELECT a.application_name, s.captured_at,
           count(x.pid) FILTER (WHERE x.state <> 'idle') AS busy,
           count(x.pid) AS open
    FROM apps AS a
    CROSS JOIN samples AS s
    LEFT JOIN activity_samples AS x ON x.application_name = a.application_name AND x.captured_at = s.captured_at
    GROUP BY a.application_name, s.captured_at
)
SELECT application_name,
       max(open) AS peak_connections,
       max(busy) AS peak_busy,
       percentile_disc(0.95) WITHIN GROUP (ORDER BY busy) AS p95_busy,
       greatest(2, ceil(percentile_disc(0.95) WITHIN GROUP (ORDER BY busy) * 1.25))::int AS pool_size
FROM active
GROUP BY application_name
ORDER BY application_name

-- Whether the pools fit the server: the connections clients may use, what the pools would
-- open, and what they hold today at the peak.
WITH pools AS (
    SELECT sum(pool_size) AS total FROM (
        WITH apps AS (SELECT DISTINCT application_name FROM activity_samples),
             samples AS (SELECT DISTINCT captured_at FROM activity_samples),
             active AS (
                 SELECT a.application_name, s.captured_at,
                        count(x.pid) FILTER (WHERE x.state <> 'idle') AS busy
                 FROM apps AS a CROSS JOIN samples AS s
                 LEFT JOIN activity_samples AS x ON x.application_name = a.application_name AND x.captured_at = s.captured_at
                 GROUP BY a.application_name, s.captured_at)
        SELECT greatest(2, ceil(percentile_disc(0.95) WITHIN GROUP (ORDER BY busy) * 1.25))::int AS pool_size
        FROM active GROUP BY application_name) AS p
),
peak AS (
    SELECT max(n) AS n FROM (SELECT count(*) AS n FROM activity_samples GROUP BY captured_at) AS per_sample
)
SELECT (SELECT setting FROM server_settings WHERE name = 'max_connections')
         - (SELECT setting FROM server_settings WHERE name = 'superuser_reserved_connections')
         - (SELECT setting FROM server_settings WHERE name = 'reserved_connections') AS available,
       peak.n AS peak_today,
       pools.total AS with_pools,
       pools.total <= (SELECT setting FROM server_settings WHERE name = 'max_connections')
                      - (SELECT setting FROM server_settings WHERE name = 'superuser_reserved_connections')
                      - (SELECT setting FROM server_settings WHERE name = 'reserved_connections') AS fits
FROM pools, peak

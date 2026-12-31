WITH shares AS (
    SELECT query, calls, total_ms, 100 * total_ms / sum(total_ms) OVER () AS percent
    FROM statements_snapshot
)
SELECT query, round(percent, 1) AS percent, round(total_ms / calls, 2) AS ms_per_call
FROM shares
WHERE percent >= 25
ORDER BY percent DESC;

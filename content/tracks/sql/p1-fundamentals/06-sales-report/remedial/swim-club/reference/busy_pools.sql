SELECT s.pool, count(*) AS visits, round(avg(v.metres), 1) AS average
FROM sessions AS s
JOIN visits AS v ON v.session_id = s.id
GROUP BY s.pool
HAVING count(*) >= 3
ORDER BY s.pool;

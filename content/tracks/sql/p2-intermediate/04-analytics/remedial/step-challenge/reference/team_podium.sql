WITH totals AS (
    SELECT p.team, p.name, sum(s.steps) AS total,
           rank() OVER (PARTITION BY p.team ORDER BY sum(s.steps) DESC) AS place
    FROM people AS p
    JOIN steps AS s ON s.person_id = p.id
    GROUP BY p.id, p.team, p.name
)
SELECT team, name, total, place
FROM totals
WHERE place <= 2
ORDER BY team, place, name;

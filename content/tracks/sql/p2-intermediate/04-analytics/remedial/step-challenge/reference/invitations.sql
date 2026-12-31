WITH RECURSIVE invited AS (
    SELECT id, name, 0 AS level
    FROM people
    WHERE name = 'Ada'
    UNION ALL
    SELECT p.id, p.name, i.level + 1
    FROM people AS p
    JOIN invited AS i ON p.invited_by = i.id
)
SELECT name, level
FROM invited
ORDER BY level, name;

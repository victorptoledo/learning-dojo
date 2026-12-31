SELECT p.name, s.day, s.steps,
       s.steps - lag(s.steps) OVER person AS change,
       sum(s.steps) OVER person AS so_far
FROM steps AS s
JOIN people AS p ON p.id = s.person_id
WINDOW person AS (PARTITION BY s.person_id ORDER BY s.day)
ORDER BY p.name, s.day;

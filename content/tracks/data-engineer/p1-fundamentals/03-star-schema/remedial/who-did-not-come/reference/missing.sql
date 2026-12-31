SELECT d.full_date, c.title, m.name
FROM fact_signup AS s
JOIN dim_date AS d USING (date_key)
JOIN dim_course AS c USING (course_key)
JOIN dim_member AS m USING (member_key)
WHERE NOT EXISTS (
    SELECT 1
    FROM fact_attendance AS a
    WHERE (a.date_key, a.course_key, a.member_key) = (s.date_key, s.course_key, s.member_key)
)
ORDER BY d.full_date, c.title, m.name;

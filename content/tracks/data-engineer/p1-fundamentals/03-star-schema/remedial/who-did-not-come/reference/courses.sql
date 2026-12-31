-- The full join has one row for each visit that was planned, or happened, or both.
WITH visits AS (
    SELECT course_key, s.member_key IS NOT NULL AS signed_up, a.member_key IS NOT NULL AS came
    FROM fact_signup AS s
    FULL JOIN fact_attendance AS a USING (date_key, course_key, member_key)
),
counted AS (
    SELECT
        course_key,
        count(*) FILTER (WHERE signed_up) AS signups,
        count(*) FILTER (WHERE signed_up AND came) AS came,
        count(*) FILTER (WHERE NOT signed_up) AS walk_ins
    FROM visits
    GROUP BY course_key
)
SELECT
    c.title,
    coalesce(n.signups, 0) AS signups,
    coalesce(n.came, 0) AS came,
    coalesce(n.walk_ins, 0) AS walk_ins,
    round(100.0 * n.came / nullif(n.signups, 0))::integer AS show_rate
FROM dim_course AS c
LEFT JOIN counted AS n USING (course_key)
ORDER BY c.title;

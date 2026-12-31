WITH per_day AS (
    SELECT DISTINCT ON (member_id, changed_at) member_id, plan, changed_at
    FROM plan_changes
    ORDER BY member_id, changed_at, change_id DESC
),
-- For counting, two versions with the same plan do not disturb.
history AS (
    SELECT member_id, plan, changed_at AS valid_from,
           lead(changed_at, 1, DATE '9999-12-31') OVER (PARTITION BY member_id ORDER BY changed_at) AS valid_to
    FROM per_day
)
SELECT coalesce(h.plan, 'none') AS plan, count(*) AS visits
FROM visits AS v
LEFT JOIN history AS h
  ON h.member_id = v.member_id AND v.visited_at >= h.valid_from AND v.visited_at < h.valid_to
GROUP BY coalesce(h.plan, 'none')
ORDER BY visits DESC, plan;

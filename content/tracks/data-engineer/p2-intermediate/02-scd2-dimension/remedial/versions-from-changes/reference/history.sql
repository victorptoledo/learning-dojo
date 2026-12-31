WITH per_day AS (
    SELECT DISTINCT ON (member_id, changed_at) member_id, plan, price_cents, changed_at
    FROM plan_changes
    ORDER BY member_id, changed_at, change_id DESC
),
compared AS (
    SELECT
        *,
        row_number() OVER w = 1
            OR (plan, price_cents) IS DISTINCT FROM (lag(plan) OVER w, lag(price_cents) OVER w) AS is_new
    FROM per_day
    WINDOW w AS (PARTITION BY member_id ORDER BY changed_at)
)
SELECT
    member_id,
    plan,
    price_cents,
    changed_at AS valid_from,
    lead(changed_at, 1, DATE '9999-12-31') OVER w AS valid_to,
    lead(changed_at) OVER w IS NULL AS is_current
FROM compared
WHERE is_new
WINDOW w AS (PARTITION BY member_id ORDER BY changed_at)
ORDER BY member_id, valid_from;

SELECT id,
       plan -> 'Plan' ->> 'Node Type' AS node_type,
       n.estimated,
       n.actual,
       round(greatest(n.estimated, n.actual, 1) / greatest(least(n.estimated, n.actual), 1), 1) AS times_off
FROM plans
CROSS JOIN LATERAL (
    SELECT (plan -> 'Plan' ->> 'Plan Rows')::numeric AS estimated,
           (plan -> 'Plan' ->> 'Actual Rows')::numeric AS actual
) AS n
ORDER BY times_off DESC, id;

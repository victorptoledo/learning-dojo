SELECT i.name, coalesce(sum(upper(l.period) - lower(l.period)), 0) AS days
FROM items AS i
LEFT JOIN loans AS l ON l.item_id = i.id
GROUP BY i.id, i.name
ORDER BY days DESC, i.name;

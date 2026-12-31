SELECT i.id, i.name
FROM items AS i
WHERE i.tags @> ARRAY['water']
  AND NOT EXISTS (
      SELECT 1
      FROM loans AS l
      WHERE l.item_id = i.id AND l.period && daterange('2026-07-10', '2026-07-12', '[]')
  )
ORDER BY i.id;

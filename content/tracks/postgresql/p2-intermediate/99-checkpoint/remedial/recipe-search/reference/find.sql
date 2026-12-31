SELECT id, title
FROM recipes
WHERE doc @@ plainto_tsquery('english', 'baked apples')
  AND info @> '{"diet": ["vegan"]}'
ORDER BY id;

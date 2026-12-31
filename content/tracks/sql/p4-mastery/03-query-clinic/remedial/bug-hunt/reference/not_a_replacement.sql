SELECT s.title
FROM shows AS s
WHERE NOT EXISTS (SELECT 1 FROM shows AS old WHERE old.replaced_by = s.id)
ORDER BY s.title;

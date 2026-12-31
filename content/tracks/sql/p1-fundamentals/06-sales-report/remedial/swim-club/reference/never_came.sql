SELECT m.name
FROM members AS m
WHERE NOT EXISTS (SELECT 1 FROM visits AS v WHERE v.member_id = m.id)
ORDER BY m.name;

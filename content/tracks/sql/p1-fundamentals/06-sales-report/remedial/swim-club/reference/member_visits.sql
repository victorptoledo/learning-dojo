SELECT m.name, count(v.session_id) AS visits, coalesce(sum(v.metres), 0) AS metres
FROM members AS m
LEFT JOIN visits AS v ON v.member_id = m.id
GROUP BY m.id, m.name
ORDER BY visits DESC, m.name;

SELECT p.name AS pet, o.name AS owner, max(v.seen_on) AS last_seen
FROM pets AS p
JOIN owners AS o ON o.id = p.owner_id
LEFT JOIN visits AS v ON v.pet_id = p.id
GROUP BY p.id, p.name, o.name
ORDER BY o.name, p.name;

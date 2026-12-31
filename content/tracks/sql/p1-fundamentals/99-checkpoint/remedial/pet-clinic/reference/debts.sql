SELECT o.name, coalesce(sum(v.price), 0) AS debt
FROM owners AS o
LEFT JOIN pets AS p ON p.owner_id = o.id
LEFT JOIN visits AS v ON v.pet_id = p.id AND v.paid_on IS NULL
GROUP BY o.id, o.name
ORDER BY debt DESC, o.name;

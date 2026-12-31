INSERT INTO members (id, name, city)
OVERRIDING SYSTEM VALUE
SELECT id, name, city
FROM restored.members
WHERE city = 'Porto'
ON CONFLICT (id) DO NOTHING;

INSERT INTO fees (id, member_id, amount)
OVERRIDING SYSTEM VALUE
SELECT f.id, f.member_id, f.amount
FROM restored.fees AS f
JOIN restored.members AS m ON m.id = f.member_id
WHERE m.city = 'Porto'
ON CONFLICT (id) DO NOTHING;

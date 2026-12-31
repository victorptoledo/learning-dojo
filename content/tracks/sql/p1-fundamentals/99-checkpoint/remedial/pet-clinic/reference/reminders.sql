INSERT INTO reminders (owner_id, amount)
SELECT p.owner_id, sum(v.price)
FROM pets AS p
JOIN visits AS v ON v.pet_id = p.id
WHERE v.paid_on IS NULL
  AND v.seen_on < DATE '2026-11-15' - 30
GROUP BY p.owner_id
HAVING sum(v.price) > 0
ON CONFLICT (owner_id) DO UPDATE SET amount = excluded.amount;

INSERT INTO invoices (guest_id, month, amount)
SELECT guest_id, DATE '2026-11-01', 5.00 * count(*)
FROM visits
WHERE came_on >= DATE '2026-11-01'
  AND came_on < DATE '2026-12-01'
GROUP BY guest_id
ON CONFLICT (guest_id, month) DO UPDATE SET amount = excluded.amount;

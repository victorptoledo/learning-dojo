UPDATE visits
SET paid_on = DATE '2026-11-15'
WHERE paid_on IS NULL
  AND pet_id IN (SELECT id FROM pets WHERE owner_id = 2);

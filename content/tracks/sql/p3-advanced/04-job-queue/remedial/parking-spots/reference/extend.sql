UPDATE spots
SET taken_until = taken_until + INTERVAL '1 hour'
WHERE id = 4
  AND plate = 'CC-33-DD'
  AND taken_until >= TIMESTAMPTZ '2026-11-15 12:00+00'
RETURNING id, taken_until;

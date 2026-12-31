UPDATE spots
SET plate = NULL, taken_until = NULL
WHERE taken_until < TIMESTAMPTZ '2026-11-15 12:00+00'
RETURNING id;

UPDATE spots
SET plate = 'AA-11-BB',
    taken_until = TIMESTAMPTZ '2026-11-15 12:00+00' + INTERVAL '2 hours'
WHERE id = (
    SELECT id
    FROM spots
    WHERE plate IS NULL AND charger
    ORDER BY level, id
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, level;

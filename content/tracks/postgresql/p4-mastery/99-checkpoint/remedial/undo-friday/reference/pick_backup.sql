SELECT label
FROM backups
WHERE finished_at < TIMESTAMPTZ '2026-12-04 17:04+00'
ORDER BY finished_at DESC
LIMIT 1;

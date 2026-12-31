-- The days and cities with something new.
CREATE TEMP TABLE touched ON COMMIT DROP AS
SELECT DISTINCT (r.started_at AT TIME ZONE 'UTC')::date AS day, r.city
FROM rides AS r
JOIN job_state AS s ON s.job = 'daily_rides'
WHERE r.loaded_at > s.loaded_until;

-- Delete and insert: a day without any ride left has no row again.
DELETE FROM daily_rides AS d
USING touched AS t
WHERE (d.day, d.city) = (t.day, t.city);

INSERT INTO daily_rides (day, city, rides, km)
SELECT t.day, t.city, count(*), sum(r.km)
FROM touched AS t
JOIN rides AS r
  ON r.city = t.city
 AND r.started_at >= t.day::timestamp AT TIME ZONE 'UTC'
 AND r.started_at < (t.day + 1)::timestamp AT TIME ZONE 'UTC'
WHERE NOT r.deleted
GROUP BY t.day, t.city;

UPDATE job_state AS s
SET loaded_until = greatest(s.loaded_until, (SELECT max(loaded_at) FROM rides))
WHERE s.job = 'daily_rides';

DROP TABLE touched;

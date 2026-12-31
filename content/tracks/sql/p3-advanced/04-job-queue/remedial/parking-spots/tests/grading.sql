-- A second session, opened with dblink, plays another driver that holds a lock.
CREATE EXTENSION IF NOT EXISTS dblink;
CREATE FUNCTION pg_temp.other_driver_locks(spot integer) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    PERFORM dblink_connect('other', 'host=/tmp dbname=dojo user=dojo');
    PERFORM dblink_exec('other', 'BEGIN');
    PERFORM * FROM dblink('other', format('SELECT id FROM spots WHERE id = %s FOR UPDATE', spot)) AS t(id integer);
END
$$;

SELECT dojo.script_eq(
    'the spot belongs to the car for two hours',
    'claim.sql',
    $$SELECT id, plate, taken_until FROM spots WHERE plate = 'AA-11-BB'$$,
    $$VALUES (5, 'AA-11-BB', TIMESTAMPTZ '2026-11-15 14:00+00')$$
);

SELECT dojo.query_eq(
    'nothing is claimed when no spot fits',
    'claim.sql',
    $$SELECT 1, 1 WHERE false$$,
    setup => $$UPDATE spots SET charger = false WHERE plate IS NULL$$
);

SELECT dojo.query_eq(
    'skips a spot that another driver holds',
    'claim.sql',
    $$VALUES (6, 1)$$,
    setup => $$SET LOCAL lock_timeout = '2s'; SELECT pg_temp.other_driver_locks(5)$$
);
SELECT dblink_disconnect('other');

SELECT dojo.query_eq(
    'extends from the current end',
    'extend.sql',
    $$VALUES (4, TIMESTAMPTZ '2026-11-15 13:30+00')$$
);

SELECT dojo.query_eq(
    'does not extend the time of another car',
    'extend.sql',
    $$SELECT 1, now() WHERE false$$,
    setup => $$UPDATE spots SET plate = 'GG-77-HH' WHERE id = 4$$
);

SELECT dojo.query_eq(
    'does not extend a time that ran out',
    'extend.sql',
    $$SELECT 1, now() WHERE false$$,
    setup => $$UPDATE spots SET taken_until = '2026-11-15 11:00+00' WHERE id = 4$$
);

SELECT dojo.query_eq(
    'releases only what is over',
    'release.sql',
    $$VALUES (1)$$
);

SELECT dojo.script_eq(
    'a released spot is free again',
    'release.sql',
    $$SELECT id FROM spots WHERE plate IS NULL AND taken_until IS NULL$$,
    $$VALUES (1), (2), (3), (5), (6)$$
);

\set again 'SELECT dojo.run_file(''refresh.sql'')'
\set all 'SELECT day, city, rides, km FROM daily_rides ORDER BY day, city'

SELECT dojo.script_eq(
    'other days stay as they are, and running twice changes nothing',
    'refresh.sql',
    :'all',
    $$VALUES (DATE '2031-05-01', 'Oslo', 99::bigint, 99.0), (DATE '2031-05-01', 'Rome', 3, 6.5),
             (DATE '2031-05-02', 'Rome', 1, 4.0), (DATE '2031-05-03', 'Oslo', 1, 2.5)$$,
    ordered => true,
    after => :'again'
);

SELECT dojo.script_eq(
    'the state moves on, only for this job',
    'refresh.sql',
    $$SELECT job, loaded_until FROM job_state ORDER BY job$$,
    $$VALUES ('daily_rides', TIMESTAMPTZ '2031-05-04 01:00+00'), ('other', TIMESTAMPTZ '2031-01-01 00:00+00')$$,
    ordered => true
);

SELECT dojo.script_eq(
    'a deleted ride leaves the sum, and an empty day disappears',
    'refresh.sql',
    :'all',
    $$VALUES (DATE '2031-05-01', 'Oslo', 99::bigint, 99.0), (DATE '2031-05-01', 'Rome', 2, 3.5), (DATE '2031-05-03', 'Oslo', 1, 2.5)$$,
    ordered => true,
    after => $$UPDATE rides SET deleted = true, loaded_at = '2031-05-05 01:00+00' WHERE ride_id IN (2, 4);
               SELECT dojo.run_file('refresh.sql')$$
);

SELECT dojo.script_eq(
    'a corrected ride replaces its old value',
    'refresh.sql',
    $$SELECT day, city, rides, km FROM daily_rides WHERE day = '2031-05-03'$$,
    $$VALUES (DATE '2031-05-03', 'Oslo', 1::bigint, 7.0)$$,
    after => $$UPDATE rides SET km = 7.0, loaded_at = '2031-05-05 01:00+00' WHERE ride_id = 6;
               SELECT dojo.run_file('refresh.sql')$$
);

SELECT dojo.script_eq(
    'days are days in UTC',
    'refresh.sql',
    $$SELECT day, city, rides, km FROM daily_rides WHERE city = 'Lima' ORDER BY day$$,
    $$VALUES (DATE '2031-06-01', 'Lima', 1::bigint, 1.0), (DATE '2031-06-02', 'Lima', 2, 5.0)$$,
    ordered => true,
    after => $$SET TIME ZONE 'America/Lima';
               INSERT INTO rides VALUES (10, 'Lima', '2031-06-01 23:59:59+00', 1, false, '2031-06-03 00:00+00'),
                   (11, 'Lima', '2031-06-02 00:00:00+00', 2, false, '2031-06-03 00:00+00'),
                   (12, 'Lima', '2031-06-02 23:00:00+00', 3, false, '2031-06-03 00:00+00');
               SELECT dojo.run_file('refresh.sql');
               SET TIME ZONE 'UTC'$$
);

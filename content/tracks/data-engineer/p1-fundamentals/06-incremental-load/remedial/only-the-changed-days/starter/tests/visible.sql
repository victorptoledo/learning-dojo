SELECT dojo.script_eq(
    'the late ride is in the sum of its own day',
    'refresh.sql',
    $$SELECT day, city, rides, km FROM daily_rides WHERE city = 'Rome' ORDER BY day$$,
    $$VALUES (DATE '2031-05-01', 'Rome', 3::bigint, 6.5), (DATE '2031-05-02', 'Rome', 1, 4.0)$$,
    ordered => true
);

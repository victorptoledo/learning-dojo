SELECT dojo.query_eq(
    'opens the songs into rows',
    'longest_songs.sql',
    $$VALUES ('Evening', 'Fog', 1000), ('Evening', 'Moon', 310), ('Morning', 'Sun', 310)$$,
    ordered => true
);

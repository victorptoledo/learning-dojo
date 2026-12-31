SELECT dojo.script_eq(
    'each month has its partition',
    'schema.sql',
    $$SELECT tableoid::regclass::text, sensor FROM readings$$,
    $$VALUES ('readings_2026_01', 'a'), ('readings_2026_02', 'b'), ('readings_rest', 'c')$$,
    after => $$INSERT INTO readings VALUES (1, 'a', '2026-01-15 00:00+00', 20), (1, 'b', '2026-02-15 00:00+00', 20),
                                           (1, 'c', '2025-06-01 00:00+00', 20)$$
);

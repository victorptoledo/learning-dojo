SELECT dojo.script_eq(
    'each line has its partition',
    'crossings.sql',
    $$SELECT tableoid::regclass::text, line FROM crossings$$,
    $$VALUES ('crossings_north', 'north'), ('crossings_south', 'south'), ('crossings_south', 'island')$$,
    after => $$INSERT INTO crossings SELECT l, now(), 10 FROM unnest(ARRAY['north', 'south', 'island']) AS l$$
);

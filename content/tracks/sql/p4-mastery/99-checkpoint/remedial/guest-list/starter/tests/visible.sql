SELECT dojo.script_eq(
    'finds a guest by part of the name',
    'find_guests.sql',
    $$SELECT id, name FROM find_guests('RUN')$$,
    $$VALUES (2, 'Bruno')$$
);

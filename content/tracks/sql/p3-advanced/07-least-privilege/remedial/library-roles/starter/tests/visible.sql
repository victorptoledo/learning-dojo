GRANT USAGE ON SCHEMA dojo TO PUBLIC;

SELECT dojo.script_eq(
    'the catalogue reads books',
    'roles.sql',
    $$SELECT id, title FROM books$$,
    $$VALUES (1, 'Emma'), (2, 'Dune')$$,
    after => 'SET LOCAL ROLE catalogue'
);

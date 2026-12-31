SELECT dojo.script_fails(
    'the catalogue cannot read readers', 'roles.sql',
    $$SELECT name FROM readers$$, '42501',
    'PUBLIC still has SELECT on readers', after => 'SET LOCAL ROLE catalogue'
);

SELECT dojo.script_fails(
    'the catalogue changes nothing', 'roles.sql',
    $$UPDATE books SET shelf = 'Z9'$$, '42501',
    'catalogue only reads', after => 'SET LOCAL ROLE catalogue'
);

SELECT dojo.script_eq(
    'the desk reads the names of readers', 'roles.sql',
    $$SELECT id, name FROM readers$$, $$VALUES (1, 'Ada'), (2, 'Bruno')$$,
    after => 'SET LOCAL ROLE desk'
);

SELECT dojo.script_fails(
    'the desk cannot read phones', 'roles.sql',
    $$SELECT phone FROM readers$$, '42501',
    'desk may read only id and name', after => 'SET LOCAL ROLE desk'
);

SELECT dojo.script_ok(
    'the desk is a member of the catalogue', 'roles.sql',
    $$SELECT pg_has_role('desk', 'catalogue', 'USAGE') AND pg_has_role('volunteer', 'desk', 'USAGE')$$,
    'use GRANT group TO member'
);

SELECT dojo.script_eq(
    'a volunteer moves a book', 'roles.sql',
    $$SELECT id, shelf FROM books$$, $$VALUES (1, 'C3'), (2, 'B2')$$,
    after => $$SET LOCAL ROLE volunteer; UPDATE books SET shelf = 'C3' WHERE id = 1$$
);

SELECT dojo.script_fails(
    'a volunteer cannot change a title', 'roles.sql',
    $$UPDATE books SET title = 'x' WHERE id = 1$$, '42501',
    'only the shelf may change', after => 'SET LOCAL ROLE volunteer'
);

SELECT dojo.script_fails(
    'a volunteer cannot delete any more', 'roles.sql',
    $$DELETE FROM books$$, '42501',
    'take back the DELETE of volunteer', after => 'SET LOCAL ROLE volunteer'
);

SELECT dojo.script_fails(
    'the desk cannot add books', 'roles.sql',
    $$INSERT INTO books VALUES (3, 'x', 'x')$$, '42501',
    'desk may not insert', after => 'SET LOCAL ROLE desk'
);

SELECT dojo.script_ok(
    'groups cannot log in and nobody is a superuser', 'roles.sql',
    $$SELECT count(*) = 2 AND bool_and(NOT rolcanlogin AND NOT rolsuper AND NOT rolcreaterole)
      FROM pg_roles WHERE rolname IN ('catalogue', 'desk')$$,
    'catalogue and desk must be plain NOLOGIN roles'
);

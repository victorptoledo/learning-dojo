-- Your roles.sql runs as the test user (a superuser); the test then switches to the role with
-- SET LOCAL ROLE and tries what it should be allowed to do.
GRANT USAGE ON SCHEMA dojo TO PUBLIC;

SELECT dojo.script_eq(
    'reporting reads every order',
    'roles.sql',
    $$SELECT count(*), sum(total) FROM orders$$,
    $$VALUES (4::bigint, 157.40)$$,
    after => 'SET LOCAL ROLE reporting'
);

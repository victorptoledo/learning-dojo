-- Some tests switch to a role with SET LOCAL ROLE after your file ran as the test user (a
-- superuser), then try what that role should or should not be able to do. 42501 is
-- insufficient_privilege. The roles need to call the dojo's test helpers:
GRANT USAGE ON SCHEMA dojo TO PUBLIC;

-- reporting
SELECT dojo.script_eq(
    'reporting reads every order',
    'roles.sql',
    $$SELECT count(*), sum(total) FROM orders$$,
    $$VALUES (4::bigint, 157.40)$$,
    after => 'SET LOCAL ROLE reporting'
);

SELECT dojo.script_eq(
    'reporting reads customer names',
    'roles.sql',
    $$SELECT id, name FROM customers$$,
    $$VALUES (1, 'Ada Lovelace'), (2, 'Grace Hopper'), (3, 'Alan Turing')$$,
    after => 'SET LOCAL ROLE reporting'
);

SELECT dojo.script_fails(
    'reporting cannot read emails or card digits',
    'roles.sql',
    $$SELECT name, email, card_last4 FROM customers$$,
    '42501',
    'reporting may read only id and name of customers',
    after => 'SET LOCAL ROLE reporting'
);

SELECT dojo.script_fails(
    'reporting cannot change orders',
    'roles.sql',
    $$UPDATE orders SET status = 'paid'$$,
    '42501',
    'reporting only reads',
    after => 'SET LOCAL ROLE reporting'
);

SELECT dojo.script_fails(
    'reporting cannot read the audit log',
    'roles.sql',
    $$SELECT * FROM audit_log$$,
    '42501',
    'the audit log is not for reporting',
    after => 'SET LOCAL ROLE reporting'
);

-- support
SELECT dojo.script_eq(
    'support corrects an email',
    'roles.sql',
    $$SELECT email FROM customers WHERE id = 1$$,
    $$VALUES ('ada@lovelace.example')$$,
    after => $$SET LOCAL ROLE support; UPDATE customers SET email = 'ada@lovelace.example' WHERE id = 1$$
);

SELECT dojo.script_fails(
    'support cannot rename customers',
    'roles.sql',
    $$UPDATE customers SET name = 'Someone' WHERE id = 1$$,
    '42501',
    'support may update only the email',
    after => 'SET LOCAL ROLE support'
);

SELECT dojo.script_fails(
    'support cannot delete customers',
    'roles.sql',
    $$DELETE FROM customers WHERE id = 3$$,
    '42501',
    'support may not delete',
    after => 'SET LOCAL ROLE support'
);

-- app
SELECT dojo.script_eq(
    'the app places an order and writes the audit log',
    'roles.sql',
    $$SELECT count(*), max(total) FROM orders$$,
    $$VALUES (5::bigint, 120.00)$$,
    after => $$SET LOCAL ROLE app;
               INSERT INTO orders (customer_id, total) VALUES (2, 120.00);
               UPDATE orders SET status = 'paid' WHERE total = 120.00;
               INSERT INTO audit_log (action) VALUES ('order placed')$$
);

SELECT dojo.script_fails(
    'the app cannot delete orders',
    'roles.sql',
    $$DELETE FROM orders WHERE id = 4$$,
    '42501',
    'the app never deletes orders: it cancels them',
    after => 'SET LOCAL ROLE app'
);

SELECT dojo.script_fails(
    'the app cannot read the audit log',
    'roles.sql',
    $$SELECT action FROM audit_log$$,
    '42501',
    'the audit log is append-only for the app',
    after => 'SET LOCAL ROLE app'
);

SELECT dojo.script_fails(
    'the app cannot rewrite the audit log',
    'roles.sql',
    $$DELETE FROM audit_log$$,
    '42501',
    'the audit log is append-only for the app',
    after => 'SET LOCAL ROLE app'
);

-- people and the first week's shortcuts
SELECT dojo.script_ok(
    'ana logs in and reports',
    'roles.sql',
    $$SELECT rolcanlogin AND pg_has_role('ana', 'reporting', 'MEMBER') FROM pg_roles WHERE rolname = 'ana'$$,
    'ana should be a login role and a member of reporting'
);

SELECT dojo.script_ok(
    'group roles do not log in and nobody is powerful',
    'roles.sql',
    $$SELECT bool_and(NOT rolsuper AND NOT rolcreaterole AND NOT rolcreatedb AND NOT rolbypassrls)
             AND NOT bool_or(rolcanlogin AND rolname IN ('reporting', 'app'))
             AND count(*) = 3
      FROM pg_roles WHERE rolname IN ('reporting', 'app', 'ana')$$,
    'reporting and app are NOLOGIN groups, and none of the three roles is a superuser or may create roles, databases or bypass row-level security'
);

SELECT dojo.script_fails(
    'customers are no longer public',
    'roles.sql',
    $$SELECT name FROM customers$$,
    '42501',
    'a role with no grants must not read customers: revoke the grant to PUBLIC',
    setup => 'CREATE ROLE outsider',
    after => 'SET LOCAL ROLE outsider'
);

SELECT dojo.script_ok(
    'the intern moved from support to reporting',
    'roles.sql',
    $$SELECT NOT pg_has_role('intern', 'support', 'MEMBER') AND pg_has_role('intern', 'reporting', 'MEMBER')$$,
    'revoke support from intern, and grant reporting'
);

SELECT dojo.script_fails(
    'the intern can no longer change emails',
    'roles.sql',
    $$UPDATE customers SET email = 'x@example.com' WHERE id = 1$$,
    '42501',
    'the intern is no longer in support',
    after => 'SET LOCAL ROLE intern'
);

SELECT dojo.script_eq(
    'reporting reads tables created later',
    'roles.sql',
    $$SELECT sum(amount) FROM refunds$$,
    $$VALUES (15.00)$$,
    after => $$CREATE TABLE refunds (order_id integer, amount numeric(10, 2));
               INSERT INTO refunds VALUES (2, 10.00), (3, 5.00);
               SET LOCAL ROLE reporting$$
);

-- who_reads_emails.sql
SELECT dojo.query_eq(
    'lists the roles that read emails',
    'who_reads_emails.sql',
    $$VALUES ('app'), ('support')$$,
    ordered => true,
    setup => $$SELECT dojo.run_file('roles.sql')$$
);

SELECT dojo.query_eq(
    'members inherit what their group may read',
    'who_reads_emails.sql',
    $$VALUES ('ana'), ('app'), ('intern'), ('reporting'), ('support')$$,
    ordered => true,
    setup => $$SELECT dojo.run_file('roles.sql'); GRANT SELECT (email) ON customers TO reporting$$
);

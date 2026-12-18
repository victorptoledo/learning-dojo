-- Group roles: they carry privileges and nobody logs in as them.
CREATE ROLE reporting NOLOGIN;
CREATE ROLE app NOLOGIN;

-- reporting: every order, and only the harmless columns of customers.
GRANT SELECT ON orders TO reporting;
GRANT SELECT (id, name) ON customers TO reporting;

-- support: reads customers and orders, and may only correct an email.
GRANT SELECT ON customers, orders TO support;
GRANT UPDATE (email) ON customers TO support;

-- app: reads and writes customers and orders but never deletes, and may only append to the
-- audit log.
GRANT SELECT, INSERT, UPDATE ON customers, orders TO app;
GRANT INSERT ON audit_log TO app;

-- People log in as themselves and get privileges through a group.
CREATE ROLE ana LOGIN IN ROLE reporting;

-- Undo the first week's shortcuts.
REVOKE SELECT ON customers FROM PUBLIC;
REVOKE support FROM intern;
GRANT reporting TO intern;

-- Tables the test user creates from now on are readable by reporting.
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO reporting;

# Roles, Privileges, GRANT and REVOKE

Every connection to a database runs as some **role**, and the database checks each statement
against that role's **privileges**. Applications usually connect as one powerful user that
owns every table, which turns any SQL injection or leaked password into full control. This
lesson covers SQL's access control (the DCL part of the language) and how to apply the
**principle of least privilege**: each role gets what its job needs and nothing more.

## Users, groups and roles

The SQL standard and most databases separate **users** (who log in) from **roles** (bundles of
privileges). PostgreSQL has only roles: a role with `LOGIN` is a user, a role without it is a
group.

```sql
CREATE ROLE reporting NOLOGIN;                  -- a group: holds privileges
CREATE ROLE ana LOGIN PASSWORD '...' IN ROLE reporting;   -- a person in that group
GRANT reporting TO bob;                         -- another member
REVOKE reporting FROM bob;                      -- membership ends
```

Members **inherit** the group's privileges. Grant privileges to groups and put people and
services in groups: when someone changes team, you change one membership, not twenty grants.
Attributes such as `SUPERUSER`, `CREATEROLE`, `CREATEDB` and `BYPASSRLS` are for
administrators only. MySQL and SQL Server spell some of this differently (`CREATE USER`,
`CREATE ROLE`, `sp_addrolemember`, logins versus users), but the model is the same.

## Privileges and GRANT

| Privilege | On | Allows |
| --- | --- | --- |
| `SELECT` | tables, views, columns | reading (also needed to use a column in `WHERE` or `RETURNING`) |
| `INSERT`, `UPDATE` | tables, columns | adding and changing rows |
| `DELETE`, `TRUNCATE` | tables | removing rows |
| `REFERENCES` | tables, columns | creating a foreign key that points at the table |
| `USAGE` | schemas, sequences, types | using them (schema: seeing the objects in it) |
| `EXECUTE` | functions, procedures | calling them |
| `CONNECT`, `CREATE`, `TEMP` | databases, schemas | connecting, creating objects |

```sql
GRANT SELECT ON orders TO reporting;
GRANT SELECT (id, name) ON customers TO reporting;        -- column privileges
GRANT SELECT, INSERT, UPDATE ON customers, orders TO app;
GRANT INSERT ON audit_log TO app;                         -- append-only
GRANT USAGE ON SCHEMA sales TO reporting;
GRANT SELECT ON ALL TABLES IN SCHEMA sales TO reporting;  -- the tables that exist now
GRANT SELECT ON orders TO auditor WITH GRANT OPTION;      -- may pass it on (use rarely)
```

The **owner** of a table (the role that created it) has every privilege and can grant them;
only the owner or a superuser can `ALTER` or `DROP` it. That is why migrations run as one
role and the application as another.

## REVOKE

`REVOKE` takes back exactly what `GRANT` gave:

```sql
REVOKE SELECT ON customers FROM PUBLIC;            -- PUBLIC means every role
REVOKE UPDATE ON orders FROM app;
REVOKE GRANT OPTION FOR SELECT ON orders FROM auditor;
REVOKE support FROM intern;                        -- a membership
```

Two traps:

- A role keeps a privilege it also gets **another way**: revoking `SELECT` from `bob` changes
  nothing if `bob` is in a group that has it, or if `PUBLIC` has it.
- `PUBLIC` has defaults: in PostgreSQL every role may `CONNECT` to a database, use `TEMP`, and
  `EXECUTE` new functions (and, before version 15, create objects in the `public` schema).
  Hardening usually starts with `REVOKE ALL ON DATABASE shop FROM PUBLIC` and
  `REVOKE CREATE ON SCHEMA public FROM PUBLIC`.

## Tables that do not exist yet

`GRANT ... ON ALL TABLES IN SCHEMA` covers today's tables only. For tables created later:

```sql
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO reporting;
```

Default privileges apply to objects created by the role that ran the statement (or the role
named with `FOR ROLE migrator`). Forgetting them is why "reporting cannot see the new table"
appears after every release.

## Hiding rows and columns

- **Column privileges** hide a column from a role; a `SELECT *` then fails with
  `permission denied`, which is safer than returning the column by accident.
- **Views** expose a shape: grant `SELECT` on a view of active customers without their card
  digits, and nothing on the table.
- **Row-level security** (`CREATE POLICY` in PostgreSQL, security predicates in SQL Server)
  filters rows per role or per tenant; the PostgreSQL track builds one.

## Seeing who can do what

```sql
SELECT has_table_privilege('reporting', 'orders', 'SELECT');
SELECT has_column_privilege('ana', 'customers', 'email', 'SELECT');  -- inherited too
SELECT grantee, privilege_type FROM information_schema.table_privileges WHERE table_name = 'orders';
SELECT rolname, rolcanlogin, rolsuper FROM pg_roles;
```

In `psql`, `\dp customers` shows a table's privileges and `\du` the roles. Audit them
regularly: grants accumulate.

## A least-privilege layout

| Role | Logs in | Gets |
| --- | --- | --- |
| `migrator` | in CI only | owns the schema; runs migrations |
| `app` | the service | `SELECT, INSERT, UPDATE` on its tables, `INSERT` on the audit log, no DDL |
| `reporting` | through people | `SELECT` on what analysts need, through views and column grants |
| people | yes | membership in groups, never direct grants |

Separate credentials per service, short-lived passwords from a secrets manager or IAM
authentication, and no application ever connecting as a superuser.

## Summary

- Roles are users and groups; grant to groups, put people in groups.
- `GRANT` and `REVOKE` work on tables, columns, schemas, sequences and functions; owners can
  do everything to their objects.
- A revoked privilege can survive through a group or `PUBLIC`.
- `ALTER DEFAULT PRIVILEGES` covers tables created later.
- Check with `has_table_privilege`, `has_column_privilege` and `information_schema`.

## Further reading

- PostgreSQL documentation, "Privileges": <https://www.postgresql.org/docs/current/ddl-priv.html>
- PostgreSQL documentation, "GRANT" and "REVOKE": <https://www.postgresql.org/docs/current/sql-grant.html>
- PostgreSQL documentation, "Role Membership": <https://www.postgresql.org/docs/current/role-membership.html>
- PostgreSQL documentation, "ALTER DEFAULT PRIVILEGES": <https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html>
- OWASP, "Database Security Cheat Sheet": <https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html>

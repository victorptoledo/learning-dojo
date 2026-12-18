# Least Privilege

The shop's tables were created by the migration user, and in its first week everybody got
everything: `SELECT` on `customers` was granted to `PUBLIC`, and the intern was put in the
`support` role. `fixture/01_shop.sql` builds `customers (id, name, email, card_last4)`,
`orders (id identity, customer_id, total, status)` and `audit_log (id identity, at, actor,
action)`, and the roles `support` (NOLOGIN) and `intern` (LOGIN, member of `support`).

| File | Kind | Task |
| --- | --- | --- |
| `roles.sql` | statements | Set up the roles below with `CREATE ROLE`, `GRANT` and `REVOKE`. |
| `who_reads_emails.sql` | one query | `role`: every role that can read `customers.email`, directly or through a group, excluding superusers and the built-in `pg_` roles, by name. |

What `roles.sql` must leave behind:

| Role | Kind | May | May not |
| --- | --- | --- | --- |
| `reporting` | group (`NOLOGIN`) | read `orders`; read `id` and `name` of `customers`; read any table created later in `public` | read emails or card digits, read the audit log, change anything |
| `support` | group (exists) | read `customers` and `orders`; change a customer's `email` | change any other column, delete |
| `app` | group (`NOLOGIN`) | read, insert and update `customers` and `orders`; **add** rows to `audit_log` | delete anything, read or change the audit log |
| `ana` | person (`LOGIN`) | everything `reporting` may, as a member of it | |
| `intern` | person (exists) | everything `reporting` may, and no longer anything of `support` | |
| `PUBLIC` | everybody | nothing on `customers` any more | |

No new role may be a superuser, create roles or databases, or bypass row-level security.

Details that matter:

- A privilege on some columns is `GRANT SELECT (id, name) ON customers TO ...`; `UPDATE (email)`
  works the same way.
- `GRANT reporting TO intern` makes the intern a member: members inherit the group's
  privileges. `REVOKE support FROM intern` ends a membership.
- Privileges on tables created **later** come from `ALTER DEFAULT PRIVILEGES`, which applies to
  tables created by the role that runs it (here, the test user).
- `has_column_privilege(role, table, column, 'SELECT')` answers for a role, inherited
  privileges included; `pg_roles` lists the roles with `rolsuper` and `rolcanlogin`.

The tests run your `roles.sql` as the test user (a superuser) and then switch to a role with
`SET LOCAL ROLE reporting` (or another) to try what it may and may not do; a refusal is
SQLSTATE `42501`. Every test runs in a transaction that is rolled back, so the roles you create
disappear after each test. Try it with `docker run -it --rm --network none -v "${PWD}:/work"
dojo-sql play`, then `BEGIN; \i roles.sql`, `SET LOCAL ROLE reporting;` and query.

There are 21 tests: 1 in `tests/visible.sql` and 20 hidden ones.

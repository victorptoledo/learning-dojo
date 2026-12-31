# Library Roles

Practice for *Least Privilege*. `fixture/01_library.sql` builds `books (id, title, shelf)` and
`readers (id, name, phone)`. Somebody granted `SELECT` on `readers` to `PUBLIC`, and the role `volunteer`
(LOGIN) may `DELETE` from `books`.

Write `roles.sql`. It must leave:

| Role | Kind | May | May not |
| --- | --- | --- | --- |
| `catalogue` | group (`NOLOGIN`) | read `books` | anything on `readers`, any change |
| `desk` | group (`NOLOGIN`) | everything `catalogue` may, as a **member** of it; read `id` and `name` of `readers`; change the `shelf` of a book | read phones, change a title, add or delete books |
| `volunteer` | person (exists) | everything `desk` may, as a member of it | delete books |
| `PUBLIC` | everybody | nothing on `readers` | |

- `GRANT SELECT (id, name) ON readers TO desk` gives some columns; `UPDATE (shelf)` works the same way.
- `GRANT catalogue TO desk` makes one group a member of another: members inherit its privileges.
- `REVOKE ... FROM` takes back exactly what `GRANT ... TO` gave.

The tests run your file as a superuser, switch to a role with `SET LOCAL ROLE` and try things. A refusal is
SQLSTATE `42501`. Every test is rolled back, roles included. Try it the same way in `play`:
`BEGIN; \i roles.sql`, `SET LOCAL ROLE desk;`, some queries, `ROLLBACK;`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

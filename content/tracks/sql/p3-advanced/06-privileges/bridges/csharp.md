---
from: csharp
status: draft
concept: "Database roles and privileges"
from_way: "SQL Server logins, users, db_datareader and db_datawriter, and an EF Core connection string with dbo rights."
native_way: "The same model in PostgreSQL: login roles, group roles, GRANT and REVOKE."
sensei_tip: "db_datareader is roughly `GRANT SELECT ON ALL TABLES` plus default privileges; give EF Core migrations their own login and the app a user without db_owner."
---

| SQL Server | PostgreSQL |
| --- | --- |
| login + database user | role with `LOGIN` |
| database role | role with `NOLOGIN` |
| `sp_addrolemember` / `ALTER ROLE ... ADD MEMBER` | `GRANT role TO member` |
| `db_owner` | table owner |

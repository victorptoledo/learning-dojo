---
from: java
status: draft
concept: "Database roles and privileges"
from_way: "One JDBC URL with one powerful user in application.yml, and Spring Security roles in the application."
native_way: "Database roles per service and per job, with GRANT and REVOKE, so the database itself refuses what the app must not do."
sensei_tip: "Give Flyway or Liquibase a migration user that owns the schema, and give the Spring datasource a user that only has SELECT, INSERT and UPDATE: a bug or an injection can then never DROP a table."
---

| Application | Database |
| --- | --- |
| `@PreAuthorize("hasRole('ADMIN')")` | `GRANT ... TO admin_role` |
| Flyway user | table owner |
| datasource user | `app` role, no DDL |

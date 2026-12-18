---
from: java
status: draft
concept: "database/sql, varargs and builds"
from_way: "JDBC with a DataSource pool (HikariCP), PreparedStatement, varargs, builders, and Maven profiles."
native_way: "database/sql with a built-in pool, QueryContext with placeholders, ...T parameters, functional options, and build tags."
sensei_tip: "sql.DB is your HikariCP DataSource; rows.Close is try-with-resources on a ResultSet; sql.ErrNoRows replaces checking rs.next() for false; functional options play the role of a builder."
---

| Java | Go |
| --- | --- |
| `DataSource` (HikariCP) | `*sql.DB` |
| `PreparedStatement` with `?` | `QueryContext(ctx, sql, args...)` |
| `rs.getString` / `wasNull()` | `Scan` into `sql.NullString` |
| `int... nums` | `nums ...int` |
| builder pattern | functional options |
| Maven profiles | build tags, `-ldflags -X` |

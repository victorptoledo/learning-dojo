---
from: java
status: draft
concept: "Auth, data and debugging"
from_way: "JDBC or JPA with HikariCP, Spring Security for passwords and sessions, and JDWP debugging from the IDE."
native_way: "A driver pool or node:sqlite with prepared statements, crypto.scrypt and hashed session tokens, and the V8 inspector."
sensei_tip: "--inspect is Node's -agentlib:jdwp: same rule, never bind it to a public interface."
---

| Java | Node.js |
| --- | --- |
| HikariCP | `pg.Pool` |
| `PreparedStatement` | `db.prepare("... ?")` |
| `BCryptPasswordEncoder` | `crypto.scrypt`, argon2 |
| `HttpSession` | session table plus cookie |
| JDWP remote debug | `--inspect` + SSH tunnel |

---
from: go
status: draft
concept: "Database roles and privileges"
from_way: "One DSN in an environment variable for both migrations (goose, migrate) and the service."
native_way: "A migration role for goose or golang-migrate, and a least-privilege role for the service's *sql.DB."
sensei_tip: "Read the two DSNs from different secrets; the service's role has no CREATE or DROP, so a mistake in a handler cannot touch the schema."
---

| Go | Database |
| --- | --- |
| goose / migrate DSN | owner role |
| service DSN | `app` role |
| `has_table_privilege` in a startup check | fail fast on missing grants |

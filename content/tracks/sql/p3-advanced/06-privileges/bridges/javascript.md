---
from: javascript
status: draft
concept: "Database roles and privileges"
from_way: "An ORM (Prisma, Drizzle, TypeORM) connected with the database owner from DATABASE_URL."
native_way: "Separate URLs: one with a migration role for `prisma migrate deploy`, one with a least-privilege role for the server."
sensei_tip: "Prisma's shadow database and migrations need DDL; the server does not. Two roles, two connection strings."
---

| Node.js | Database |
| --- | --- |
| `prisma migrate deploy` | owner role |
| the server's pool | `app` role |
| Metabase or a BI tool | `reporting` role |

---
from: go
status: draft
concept: "Auth, data and debugging"
from_way: "database/sql with a pool, golang.org/x/crypto for bcrypt or scrypt, and Delve."
native_way: "pg.Pool or node:sqlite, node:crypto's scrypt and timingSafeEqual, and the inspector."
sensei_tip: "crypto.timingSafeEqual is subtle.ConstantTimeCompare, and a pg.Pool is your *sql.DB: create it once at startup."
---

| Go | Node.js |
| --- | --- |
| `*sql.DB` | `pg.Pool` |
| `tx, _ := db.BeginTx` | `BEGIN` on one client |
| `scrypt.Key` | `crypto.scryptSync` |
| `subtle.ConstantTimeCompare` | `timingSafeEqual` |
| `dlv attach` | `--inspect` + attach |

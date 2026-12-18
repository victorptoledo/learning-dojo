---
from: python
status: draft
concept: "Auth, data and debugging"
from_way: "sqlite3 or psycopg with parameters, passlib or Django's hashers, Django sessions, and pdb or debugpy."
native_way: "node:sqlite or pg with placeholders, crypto.scrypt, hashed opaque tokens, and --inspect."
sensei_tip: "node:sqlite feels like Python's sqlite3: synchronous, in the standard library, ? placeholders; just remember that in Node a synchronous call blocks every request."
---

| Python | Node.js |
| --- | --- |
| `sqlite3.connect` | `new DatabaseSync()` |
| `cur.execute(sql, params)` | `db.prepare(sql).run(...params)` |
| `hashlib.scrypt` | `crypto.scryptSync` |
| `secrets.token_urlsafe` | `randomBytes(32).toString("base64url")` |
| debugpy | `--inspect` |

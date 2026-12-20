---
from: javascript
status: draft
concept: "database/sql, varargs and builds"
from_way: "node-postgres pools, async queries, rest parameters, options objects, environment variables at build time."
native_way: "A pooled sql.DB, context-aware queries, ...T parameters, functional options, build tags and linker flags."
sensei_tip: "pool.query(text, values) maps to db.QueryContext(ctx, text, args...); a JavaScript options object becomes either a config struct or functional options."
---

| JavaScript | Go |
| --- | --- |
| `new Pool()` | `sql.Open` |
| `pool.query('... $1', [v])` | `db.QueryContext(ctx, "... $1", v)` |
| `function f(...xs)` | `func f(xs ...T)` |
| `f(...arr)` | `f(arr...)` |
| `new Server({ timeout })` | `New(WithTimeout(d))` |
| `process.env` at build | `-ldflags "-X main.version=..."` |

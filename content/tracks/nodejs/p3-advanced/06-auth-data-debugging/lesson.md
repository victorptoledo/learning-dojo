# Authentication, Data Access and Debugging in Node.js

Most Node.js services store data, know who is calling, and sooner or later misbehave in a way
that logs do not explain. This lesson covers how to reach databases from Node.js, how to
authenticate users safely, and how to debug a running process.

## Data access

### Drivers, pools and parameters

Every database has a driver: `pg` or `postgres` for PostgreSQL, `mysql2`, `mongodb`, `ioredis`.
Node.js 22.5+ also ships **`node:sqlite`**, a synchronous SQLite driver with no install:

```ts
import { DatabaseSync } from "node:sqlite";

const db = new DatabaseSync("app.db");
const user = db.prepare("SELECT id, email FROM users WHERE email = ?").get(email);
const { lastInsertRowid } = db.prepare("INSERT INTO users (email) VALUES (?)").run(email);
```

Network databases use a **pool** shared by the whole process:

```ts
import pg from "pg";
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL, max: 10 });
const { rows } = await pool.query("SELECT * FROM orders WHERE customer_id = $1", [customerId]);
```

- **Always parameterise** (`?`, `$1`): values travel separately from the SQL, so input cannot
  change the query (SQL injection). Template literals with values pasted in are the classic bug;
  tagged-template libraries (`postgres`, `sql` from Slonik) parameterise for you.
- **Transactions** run on one connection: `BEGIN`, statements, `COMMIT`, and `ROLLBACK` on any
  error (`const client = await pool.connect()` with `try/finally client.release()`).
- Size the pool for the database's limits, not for traffic; with several processes or
  serverless functions, put a pooler such as PgBouncer in front.
- **Query builders and ORMs**: Kysely and Drizzle (typed SQL), Prisma and TypeORM (models and
  migrations). They save boilerplate; know the SQL they generate (watch for N+1 queries).
- **Migrations** are versioned files applied in order by a tool (the ORM's, or node-pg-migrate,
  Knex, dbmate), never by hand in production.
- Redis (`ioredis`) for caches, rate limits and sessions; MongoDB's driver for documents.

### Synchronous APIs and the event loop

`node:sqlite`'s `DatabaseSync` blocks the event loop while a query runs, which is fine for small
local databases, CLIs and tests, and wrong for long queries in a busy server (move them to a
worker thread). Network drivers are asynchronous.

## Authentication

### Passwords

Never store passwords; store a **slow, salted hash**:

```ts
import { randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

const salt = randomBytes(16);
const hash = scryptSync(password, salt, 32, { N: 16384, r: 8, p: 1 });
// store "scrypt$16384$8$1$<salt>$<hash>" so the cost can be raised later
```

`scrypt` is built in; `argon2` and `bcrypt` are packages. Verify by recomputing with the stored
salt and parameters and comparing with `timingSafeEqual`. Give the same error for "no such user"
and "wrong password" so attackers cannot enumerate accounts, rate-limit login attempts, and
offer multi-factor authentication.

### Sessions or tokens

| | Server-side sessions | Stateless tokens (JWT) |
| --- | --- | --- |
| Client holds | an opaque random ID in a cookie | a signed token with claims |
| Server holds | the session (database, Redis) | nothing, only the signing key |
| Revoke | delete the row | hard: short expiry plus refresh tokens or a deny list |
| Fits | web apps on one domain | service-to-service, APIs with many verifiers |

- **Opaque tokens**: 32 bytes from `randomBytes`, stored **hashed** (SHA-256 is enough for
  random tokens), with an expiry. A leaked database then does not leak live sessions.
- **Cookies**: `HttpOnly` (no JavaScript access), `Secure`, `SameSite=Lax` or `Strict`, a path,
  and a lifetime. `SameSite` plus CSRF tokens for state-changing forms.
- **JWTs**: verify the signature and `exp`, `iss`, `aud` with a library (`jose`), pin the
  algorithm, keep them short-lived, never put secrets in claims.
- **Revoke** sessions on logout, on password change and on suspicious activity.
- **OAuth 2 and OpenID Connect**: "Sign in with ..." and single sign-on use the authorisation
  code flow with PKCE; use a maintained library or an identity provider instead of writing it.
- Passport.js and framework plugins (Fastify, NestJS guards) wire these strategies into
  middleware; the concepts are the same.

## Debugging

`console.log` goes a long way; the debugger goes further:

```text
node --inspect server.ts            # listen for a debugger on 127.0.0.1:9229
node --inspect-brk server.ts        # and stop on the first line
node --inspect-wait server.ts       # wait for a debugger before running
node --test --inspect-brk tests/    # debug tests
```

- Attach **Chrome DevTools** (`chrome://inspect`) or **VS Code** (a "Node.js: Attach" or launch
  configuration, or the JavaScript Debug Terminal). Breakpoints, conditional breakpoints and
  logpoints, the call stack across `await`, watch expressions, and "pause on exceptions".
- A `debugger;` statement pauses when a debugger is attached.
- **Never expose the inspector**: it runs any code. Keep it on `127.0.0.1` and reach remote
  processes through an SSH tunnel; `kill -USR1 <pid>` turns it on in a running process on Linux.
- Beyond the debugger: `--trace-warnings`, `--trace-uncaught`, `NODE_DEBUG=http,net` for core
  modules, the `debug` package, `--cpu-prof` and `--heap-prof`, heap snapshots in DevTools for
  leaks, and `node --watch` to restart on changes.

## Summary

- Parameterise every query, share one pool, run transactions on one connection, version the
  schema with migrations; `node:sqlite` gives SQLite with no dependency.
- Hash passwords with scrypt, argon2 or bcrypt and compare in constant time; give uniform login
  errors.
- Prefer opaque, hashed, expiring session tokens in secure cookies; use JWTs where stateless
  verification matters, short-lived; revoke on password change.
- Debug with `--inspect` and DevTools or VS Code, locally or through a tunnel.

## Further reading

- Node.js docs, `node:sqlite`: <https://nodejs.org/api/sqlite.html>
- Node.js docs, "Debugging Node.js": <https://nodejs.org/en/learn/getting-started/debugging>
- Node.js docs, `crypto.scrypt`: <https://nodejs.org/api/crypto.html#cryptoscryptpassword-salt-keylen-options-callback>
- OWASP Session Management Cheat Sheet: <https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html>
- OWASP Authentication Cheat Sheet: <https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html>
- node-postgres, "Pooling": <https://node-postgres.com/features/pooling>

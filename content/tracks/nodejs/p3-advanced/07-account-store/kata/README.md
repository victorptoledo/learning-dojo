# Account Store

Accounts and sessions for a Node.js service, on the built-in `node:sqlite` and `node:crypto`,
with no packages. `schema.ts` (given) creates two tables:

```sql
users    (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL)
sessions (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users ON DELETE CASCADE,
          expires_at INTEGER NOT NULL)  -- milliseconds since the epoch
```

Write `accounts.ts`. Always use prepared statements with `?` parameters: never paste a value into
SQL.

## Passwords

- `hashPassword(password)`: `crypto.scryptSync` with `N = 16384`, `r = 8`, `p = 1`, a 32-byte
  key and a fresh 16-byte random salt, stored as
  `scrypt$16384$8$1$<salt base64>$<hash base64>`.
- `verifyPassword(password, stored)`: recompute with the stored parameters and salt and compare
  with `crypto.timingSafeEqual`. A malformed stored value returns `false`, never throws.

## `Accounts(db, { now?, sessionTtlMs? })`

`now` defaults to `Date.now`, `sessionTtlMs` to one hour. Errors are `AuthError`s with a `code`.

- `register(email, password)`: trim and lower-case the e-mail; `invalid-email` unless it is
  `something@something` without spaces; `weak-password` when the password has fewer than 12
  characters; `email-taken` when the `UNIQUE` constraint fails. Returns the new id.
- `login(email, password)`: on success, a token of 32 bytes from `crypto.randomBytes`, as
  base64url. Store only its **SHA-256 hex** in `sessions`, expiring at `now() + sessionTtlMs`. A
  wrong password and an unknown e-mail both throw `invalid-credentials` (verify against a dummy
  hash when the user does not exist, so both take about as long).
- `authenticate(token)`: `{ id, email }` for a live session, or `null`. A session whose
  `expires_at` is not after `now()` is expired: delete it and return `null`.
- `logout(token)`: delete that session.
- `changePassword(userId, old, new)`: `invalid-credentials` when `old` is wrong, `weak-password`
  for a short `new`; otherwise, in **one transaction**, store the new hash and delete every
  session of that user.

There are 2 tests in `tests/visible.test.ts` and 12 hidden ones.

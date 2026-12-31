# API Keys

Practice for *Account Store*. Programs do not log in with a password; they send a key. Write the class `ApiKeys` in
`keys.ts`. It works on this table, which `createSchema(db)` in the same file already creates:

```sql
api_keys (id TEXT PRIMARY KEY, owner TEXT NOT NULL, secret_hash BLOB NOT NULL, revoked INTEGER NOT NULL DEFAULT 0)
```

A key looks like `dojo_<id>_<secret>`: the id is 8 random bytes and the secret 32 random bytes, both in **hex**. The id finds
the row, and the secret proves that the caller is the right one.

| Method | Does |
| --- | --- |
| `issue(owner)` | makes a key, stores the id, the owner and the **SHA-256** of the secret (32 raw bytes), and returns the key. This is the only time anybody sees it |
| `check(key)` | returns the owner, or `null` when the key is malformed, unknown, revoked or has a wrong secret. It never throws |
| `revoke(key)` | revokes a valid key and returns `true`; otherwise returns `false` |
| `list(owner)` | the ids of the owner's keys that are not revoked, sorted |

- Compare the two hashes with `crypto.timingSafeEqual`. It throws when the lengths differ, but two SHA-256 hashes always have
  32 bytes.
- Use prepared statements with `?`. `node:sqlite` returns a BLOB as a `Uint8Array`.

Why a fast hash here, when passwords need scrypt? A password is short and people reuse it, so a thief can guess. Nobody
guesses 32 random bytes.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

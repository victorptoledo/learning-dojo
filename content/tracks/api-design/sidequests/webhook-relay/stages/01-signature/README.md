Write `Signature`.

| Method | Does |
| --- | --- |
| `sign(secret, timestamp, body)` | `t=<timestamp>,v1=<hex>` where `hex` is the lower-case HMAC-SHA256, keyed with the secret, of `<timestamp>.<body>` (UTF-8) |
| `verify(header, body, secrets, now)` | a `Result`: `VALID`, `MALFORMED`, `STALE` or `BAD_SIGNATURE` |

**Verifying**, in this order:

1. **Parse.** The header is comma-separated `key=value` items (spaces around them are ignored).
   It needs exactly one `t` (digits, at most 18) and at least one `v1` (64 lower-case hex
   characters); other keys (`v0`, future schemes) are ignored. A missing (`null`) header, an
   item without `=`, a bad `t` or `v1`, a second `t`, or no `t` or `v1` at all is `MALFORMED`.
2. **Freshness.** More than `TOLERANCE_SECONDS` (300) between `t` and `now`, either way, is
   `STALE`: a captured delivery cannot be replayed later.
3. **Signature.** `VALID` when any `v1` equals the HMAC computed with any of the secrets;
   compare with `MessageDigest.isEqual`, which takes the same time whatever the bytes, so the
   comparison leaks nothing. Otherwise `BAD_SIGNATURE`.

> [!TIP]
> Several `v1` values and several secrets are how a secret is **rotated** without downtime:
> the sender signs with the old and new secret for a while, the receiver accepts either.

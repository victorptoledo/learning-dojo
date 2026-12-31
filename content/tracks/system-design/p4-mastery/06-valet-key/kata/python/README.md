# Valet Key and Claim Check (Python)

Two cloud design patterns that keep large data away from your application servers and your
message bus. You write `ValetKeys` and `ClaimCheck`; the rest is given.

## 1. `ValetKeys`: signed URLs for direct access to storage

`ValetKeys(secret, now)` needs a secret of at least 32 bytes (`ValueError` otherwise). `now` is
a function that returns a `datetime`.

`issue(object_key, permission, ttl, max_bytes)`, with a `timedelta` as `ttl`, returns

```text
/objects/<objectKey>?perm=<read|write>&exp=<epoch seconds>&max=<maxBytes>&sig=<signature>
```

- `exp` is the time of the clock plus `ttl`, in whole epoch seconds.
- `sig` is the **HMAC-SHA256** of `object_key + "\n" + perm + "\n" + exp + "\n" + max` (UTF-8),
  keyed with the secret, as 64 lowercase hex digits.
- Keep keys narrow and short-lived: `ttl` must be positive and at most one hour, `max_bytes`
  positive, and the object key must match `[A-Za-z0-9][A-Za-z0-9._/-]*` (at most 256
  characters) without `..` or `//`. Anything else is a `ValueError`.

`verify(url, needed, content_length)` checks, **in this order**, and returns the first failure
as a `Check`:

1. `Check.MALFORMED`: not `/objects/<key>?...`, a key that `issue` would refuse, parameters
   other than exactly `perm`, `exp`, `max` and `sig` once each (any order), a `perm` that is
   not `read` or `write`, or an `exp` or `max` that is not a number.
2. `Check.BAD_SIGNATURE`: the signature does not match the URL's fields. Compare in **constant
   time** (`hmac.compare_digest`; give it bytes, because it refuses text that is not ASCII) so
   an attacker cannot learn the signature byte by byte.
3. `Check.EXPIRED`: the clock is at or past `exp`.
4. `Check.WRONG_PERMISSION`: the URL's `perm` is not the one `needed`.
5. `Check.TOO_LARGE`: `content_length` is above `max`.

Otherwise `Check.OK`.

## 2. `ClaimCheck`: big payloads stay off the bus

`ClaimCheck(store, inline_limit)` (`inline_limit >= 0`, or `ValueError`).

- `wrap(payload)`: a payload of at most `inline_limit` bytes travels inline
  (`Envelope(inline=payload)`) and the store is not touched. A larger one is stored under the
  id `sha256:<the 64 lowercase hex digits of its SHA-256>` and the envelope carries only that
  claim (`Envelope(claim=...)`). The same payload is stored **once**: do not write an id the
  store already has.
- `unwrap(envelope)`: returns the inline payload, or fetches the claimed one. A claim that is
  not in the store, or whose content no longer has the claimed hash, raises `RuntimeError` with
  a message that contains the claim.

The two visible tests are a first look; the grading tests check every rule above.

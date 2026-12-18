# Valet Key and Claim Check

Two cloud design patterns that keep large data away from your application servers and your
message bus. You write `ValetKeys` and `ClaimCheck`; the rest is given.

## 1. `ValetKeys`: signed URLs for direct access to storage

`new ValetKeys(secret, clock)` needs a secret of at least 32 bytes (`IllegalArgumentException`
otherwise) and keeps its own copy of it.

`issue(objectKey, permission, ttl, maxBytes)` returns

```text
/objects/<objectKey>?perm=<read|write>&exp=<epoch seconds>&max=<maxBytes>&sig=<signature>
```

- `exp` is `clock.instant() + ttl` in epoch seconds.
- `sig` is the **HMAC-SHA256** of `objectKey + "\n" + perm + "\n" + exp + "\n" + max` (UTF-8),
  keyed with the secret, as 64 lowercase hex digits.
- Keep keys narrow and short-lived: `ttl` must be positive and at most `MAX_TTL` (one hour),
  `maxBytes` positive, and the object key must match `[A-Za-z0-9][A-Za-z0-9._/-]*` (at most 256
  characters) without `..` or `//`. Anything else is an `IllegalArgumentException`.

`verify(url, needed, contentLength)` checks, **in this order**, and returns the first failure:

1. `MALFORMED`: not `/objects/<key>?...`, a key that `issue` would refuse, parameters other than
   exactly `perm`, `exp`, `max` and `sig` once each (any order), a `perm` that is not `read` or
   `write`, or an `exp` or `max` that is not a number.
2. `BAD_SIGNATURE`: the signature does not match the URL's fields. Compare in **constant time**
   (`MessageDigest.isEqual`) so an attacker cannot learn the signature byte by byte.
3. `EXPIRED`: the clock is at or past `exp`.
4. `WRONG_PERMISSION`: the URL's `perm` is not the one `needed`.
5. `TOO_LARGE`: `contentLength` is above `max`.

Otherwise `OK`.

## 2. `ClaimCheck`: big payloads stay off the bus

`new ClaimCheck(store, inlineLimit)` (`inlineLimit >= 0`).

- `wrap(payload)`: a payload of at most `inlineLimit` bytes travels inline
  (`new Envelope(copy, null)`) and the store is not touched. A larger one is stored under
  `"sha256:" + hex(SHA-256(payload))` and the envelope carries only that claim
  (`new Envelope(null, id)`). The same payload is stored **once**: do not `put` an id the store
  already has.
- `unwrap(envelope)`: returns a copy of the inline payload, or fetches the claimed one. A claim
  that is not in the store, or whose content no longer has the claimed hash, throws
  `IllegalStateException` whose message contains the claim.

There are 2 tests in `src/test/java/dojo/ValetKeyTest.java` and 12 hidden ones.

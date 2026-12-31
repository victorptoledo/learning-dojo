# Valet Key and Claim Check (C#)

Two cloud design patterns that keep large data away from your application servers and your
message bus. You write `ValetKeys` and `ClaimCheck`; the rest is given.

## 1. `ValetKeys`: signed URLs for direct access to storage

`new ValetKeys(secret, clock)` needs a secret of at least 32 bytes (`ArgumentException`
otherwise) and keeps its own copy of it. `clock` is a `TimeProvider`.

`Issue(objectKey, permission, ttl, maxBytes)`, with a `TimeSpan` as `ttl`, returns

```text
/objects/<objectKey>?perm=<read|write>&exp=<epoch seconds>&max=<maxBytes>&sig=<signature>
```

- `exp` is the time of the clock plus `ttl`, in whole epoch seconds.
- `sig` is the **HMAC-SHA256** of `objectKey + "\n" + perm + "\n" + exp + "\n" + max` (UTF-8),
  keyed with the secret, as 64 lowercase hex digits.
- Keep keys narrow and short-lived: `ttl` must be positive and at most one hour, `maxBytes`
  positive, and the object key must match `[A-Za-z0-9][A-Za-z0-9._/-]*` (at most 256
  characters) without `..` or `//`. Anything else is an `ArgumentException` (or a subclass).

`Verify(url, needed, contentLength)` checks, **in this order**, and returns the first failure
as a `Check`:

1. `Check.Malformed`: not `/objects/<key>?...`, a key that `Issue` would refuse, parameters
   other than exactly `perm`, `exp`, `max` and `sig` once each (any order), a `perm` that is
   not `read` or `write`, or an `exp` or `max` that is not a number.
2. `Check.BadSignature`: the signature does not match the URL's fields. Compare in **constant
   time** (`CryptographicOperations.FixedTimeEquals`) so an attacker cannot learn the signature
   byte by byte.
3. `Check.Expired`: the clock is at or past `exp`.
4. `Check.WrongPermission`: the URL's `perm` is not the one `needed`.
5. `Check.TooLarge`: `contentLength` is above `max`.

Otherwise `Check.Ok`.

## 2. `ClaimCheck`: big payloads stay off the bus

`new ClaimCheck(store, inlineLimit)` (`inlineLimit >= 0`, or `ArgumentException`).

- `Wrap(payload)`: a payload of at most `inlineLimit` bytes travels inline
  (`new Envelope(copy, null)`) and the store is not touched. A larger one is stored under the
  id `sha256:<the 64 lowercase hex digits of its SHA-256>` and the envelope carries only that
  claim (`new Envelope(null, id)`). The same payload is stored **once**: do not write an id the
  store already has.
- `Unwrap(envelope)`: returns a copy of the inline payload, or fetches the claimed one. A claim
  that is not in the store, or whose content no longer has the claimed hash, throws
  `InvalidOperationException` with a message that contains the claim.

The two visible tests are a first look; the grading tests check every rule above.

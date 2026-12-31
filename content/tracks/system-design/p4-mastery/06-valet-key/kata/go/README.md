# Valet Key and Claim Check (Go)

Two cloud design patterns that keep large data away from your application servers and your
message bus. You write `Keys` and `ClaimCheck` in the package `valet`; the rest is given.

## 1. `Keys`: signed URLs for direct access to storage

`NewKeys(secret, now)` needs a secret of at least 32 bytes (it returns an error otherwise) and
keeps its own copy of it. `now` is a `func() time.Time`.

`Issue(objectKey, permission, ttl, maxBytes)` returns, with a `nil` error,

```text
/objects/<objectKey>?perm=<read|write>&exp=<epoch seconds>&max=<maxBytes>&sig=<signature>
```

- `exp` is the time of the clock plus `ttl`, in whole epoch seconds.
- `sig` is the **HMAC-SHA256** of `objectKey + "\n" + perm + "\n" + exp + "\n" + max` (UTF-8),
  keyed with the secret, as 64 lowercase hex digits.
- Keep keys narrow and short-lived: `ttl` must be positive and at most one hour, `maxBytes`
  positive, and the object key must match `[A-Za-z0-9][A-Za-z0-9._/-]*` (at most 256
  characters) without `..` or `//`. Anything else is an error.

`Verify(url, needed, contentLength)` checks, **in this order**, and returns the first failure
as a `Check`:

1. `Malformed`: not `/objects/<key>?...`, a key that `Issue` would refuse, parameters other
   than exactly `perm`, `exp`, `max` and `sig` once each (any order), a `perm` that is not
   `read` or `write`, or an `exp` or `max` that is not a number.
2. `BadSignature`: the signature does not match the URL's fields. Compare in **constant time**
   (`hmac.Equal`) so an attacker cannot learn the signature byte by byte.
3. `Expired`: the clock is at or past `exp`.
4. `WrongPermission`: the URL's `perm` is not the one `needed`.
5. `TooLarge`: `contentLength` is above `max`.

Otherwise `OK`.

## 2. `ClaimCheck`: big payloads stay off the bus

`NewClaimCheck(store, inlineLimit)` (`inlineLimit >= 0`, or an error).

- `Wrap(payload)`: a payload of at most `inlineLimit` bytes travels inline
  (`Envelope{Inline: copy}`) and the store is not touched. A larger one is stored under the id
  `sha256:<the 64 lowercase hex digits of its SHA-256>` and the envelope carries only that
  claim (`Envelope{Claim: id}`). The same payload is stored **once**: do not write an id the
  store already has.
- `Unwrap(envelope)`: returns a copy of the inline payload, or fetches the claimed one. A claim
  that is not in the store, or whose content no longer has the claimed hash, returns an error
  whose message contains the claim.

The two visible tests are a first look; the grading tests check every rule above.

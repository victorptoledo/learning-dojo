# Valet Key and Claim Check (TypeScript)

Two cloud design patterns that keep large data away from your application servers and your
message bus. You write `ValetKeys` and `ClaimCheck`; the rest is given.

## 1. `ValetKeys`: signed URLs for direct access to storage

`new ValetKeys(secret, now)` needs a secret of at least 32 bytes (`RangeError` otherwise) and
keeps its own copy of it. `now` is a function that returns milliseconds since the epoch.

`issue(objectKey, permission, ttl, maxBytes)`, with `ttl` in milliseconds, returns

```text
/objects/<objectKey>?perm=<read|write>&exp=<epoch seconds>&max=<maxBytes>&sig=<signature>
```

- `exp` is the time of the clock plus `ttl`, in whole epoch seconds.
- `sig` is the **HMAC-SHA256** of `objectKey + "\n" + perm + "\n" + exp + "\n" + max` (UTF-8),
  keyed with the secret, as 64 lowercase hex digits.
- Keep keys narrow and short-lived: `ttl` must be positive and at most one hour, `maxBytes`
  positive, and the object key must match `[A-Za-z0-9][A-Za-z0-9._/-]*` (at most 256
  characters) without `..` or `//`. Anything else is a `RangeError`.

`verify(url, needed, contentLength)` checks, **in this order**, and returns the first failure
as a `Check`, a union of strings:

1. `"malformed"`: not `/objects/<key>?...`, a key that `issue` would refuse, parameters other
   than exactly `perm`, `exp`, `max` and `sig` once each (any order), a `perm` that is not
   `read` or `write`, or an `exp` or `max` that is not a number.
2. `"bad-signature"`: the signature does not match the URL's fields. Compare in **constant
   time** (`timingSafeEqual` from `node:crypto`, which throws when the lengths differ: check
   them first) so an attacker cannot learn the signature byte by byte.
3. `"expired"`: the clock is at or past `exp`.
4. `"wrong-permission"`: the URL's `perm` is not the one `needed`.
5. `"too-large"`: `contentLength` is above `max`.

Otherwise `"ok"`.

## 2. `ClaimCheck`: big payloads stay off the bus

`new ClaimCheck(store, inlineLimit)` (`inlineLimit >= 0`, or `RangeError`). The store is across
the network, so `wrap` and `unwrap` return promises.

- `wrap(payload)`: a payload of at most `inlineLimit` bytes travels inline (`{ inline: copy }`)
  and the store is not touched. A larger one is stored under the id
  `sha256:<the 64 lowercase hex digits of its SHA-256>` and the envelope carries only that
  claim (`{ claim: id }`). The same payload is stored **once**: do not write an id the store
  already has.
- `unwrap(envelope)`: resolves to a copy of the inline payload, or fetches the claimed one. A
  claim that is not in the store, or whose content no longer has the claimed hash, rejects with
  an `Error` whose message contains the claim.

The two visible tests are a first look; the grading tests check every rule above.

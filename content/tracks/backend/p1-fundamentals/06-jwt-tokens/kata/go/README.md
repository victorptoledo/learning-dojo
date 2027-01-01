# JWT from Scratch (Go)

Implement `Service` in `service.go`: issue and verify **HS256** JSON Web Tokens with nothing
but the standard library. `Claims` and the errors are in `claims.go`. Real projects use a
library for this; write it once to know what the library must check.

## Issuing

```text
token = base64url(header) + "." + base64url(payload) + "." + base64url(signature)

header    = {"alg":"HS256","typ":"JWT"}
payload   = {"sub":"ada","exp":1794650400,"roles":["USER"]}     exp = now + lifetime, in epoch seconds
signature = HMAC-SHA256(secret, base64url(header) + "." + base64url(payload))
```

**base64url** is Base64 with `-` and `_` instead of `+` and `/`, and **no `=` padding**. "Now"
comes from the function `now` given to `NewService`, so tests control time.

## Verifying

Check in this order and return the error:

| Problem | Error |
| --- | --- |
| an empty token, not exactly three parts, a part that is not base64url, or a part that is not a JSON object | `ErrMalformed` |
| the header's `alg` is not `HS256` (for example `none`) | `ErrUnsupportedAlgorithm` |
| the signature does not match (compare with `hmac.Equal`, in constant time) | `ErrBadSignature` |
| `sub` or `exp` missing | `ErrMalformed` |
| now is at or after `exp` | `ErrExpired` |

Otherwise return the `Claims` (the roles are empty when the token has none).

The algorithm is checked **before** the signature, and only the one you expect is accepted:
letting the token choose its own algorithm is the classic JWT vulnerability.

> Tip: `base64.RawURLEncoding` encodes and decodes without padding.
> `hmac.New(sha256.New, secret)` is a writer whose `Sum(nil)` is the signature. A pointer field
> (`*int64`) tells a missing `exp` from a zero.

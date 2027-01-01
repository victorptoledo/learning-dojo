# JWT from Scratch (Python)

Implement `JwtService` in `jwt_service.py`: issue and verify **HS256** JSON Web Tokens with
nothing but the standard library. `Claims` and `InvalidToken` are in `claims.py`. Real projects
use a library for this; write it once to know what the library must check.

## Issuing

```text
token = base64url(header) + "." + base64url(payload) + "." + base64url(signature)

header    = {"alg":"HS256","typ":"JWT"}
payload   = {"sub":"ada","exp":1794650400,"roles":["USER"]}     exp = now + lifetime, in epoch seconds
signature = HMAC-SHA256(secret, base64url(header) + "." + base64url(payload))
```

**base64url** is Base64 with `-` and `_` instead of `+` and `/`, and **no `=` padding**. "Now"
comes from the function `now` given to the constructor, so tests control time.

## Verifying

Check in this order and raise `InvalidToken` with the reason:

| Problem | Reason |
| --- | --- |
| `None`, not exactly three parts, a part that is not base64url, or a part that is not a JSON object | `malformed` |
| the header's `alg` is not `HS256` (for example `none`) | `unsupported algorithm` |
| the signature does not match (compare with `hmac.compare_digest`, in constant time) | `bad signature` |
| `sub` or `exp` missing | `malformed` |
| now is at or after `exp` | `expired` |

Otherwise return the `Claims` (the roles are empty when the token has none).

The algorithm is checked **before** the signature, and only the one you expect is accepted:
letting the token choose its own algorithm is the classic JWT vulnerability.

> Tip: `base64.urlsafe_b64encode(data, padded=False)` encodes. Do not decode with
> `urlsafe_b64decode`, which skips characters that are not base64url;
> `base64.b64decode(text, altchars=b"-_", validate=True, padded=False)` raises a `ValueError`
> on them. `hmac.digest(key, message, "sha256")` is the signature, and a `JSONDecodeError` is a
> `ValueError` too.

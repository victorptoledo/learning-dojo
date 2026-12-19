**Security headers.** Add an HTTP middleware that gives every response, errors included:

- `Strict-Transport-Security` with a `max-age` of at least a year;
- `X-Content-Type-Options: nosniff`;
- a `Referrer-Policy` (`strict-origin-when-cross-origin`, `same-origin` or `no-referrer`);
- a `Content-Security-Policy` with `frame-ancestors 'none'` (`default-src 'none'` for the JSON
  answers), unless the route set its own.

The note page runs one inline script. Instead of `'unsafe-inline'`, give it a **nonce**: a new
random value (`secrets.token_urlsafe(16)`) for every response, in the script tag
(`<script nonce="...">`) and in the page's own policy (`script-src 'nonce-...'`), with
`default-src 'none'` and `frame-ancestors 'none'`. An injected script has no nonce and does not run.

**API tokens.** `/api/notes` takes `Authorization: Bearer <JWT>`. `verify_token` trusts the
token's own header: `"alg": "none"` skips the signature. The server decides, not the token:

- the header must say `"alg": "HS256"` exactly (`none`, `None`, `HS512`, `RS256` are refused: the
  last is the **algorithm confusion** attack), a `typ` other than `JWT` and any `crit` are refused;
- the signature is compared with `hmac.compare_digest`;
- `iss` is `https://notes.example`, `aud` is `notes-api` or a list that contains it;
- `exp` is required and must be an integer; with 30 seconds of leeway for clock skew, a token is
  refused after `exp + 30` and, when it has an `nbf`, before `nbf - 30`; `sub` must be a string;
- anything malformed (wrong number of parts, bad Base64, not JSON) is a `TokenError`, so the
  API answers `401`, never `500`.

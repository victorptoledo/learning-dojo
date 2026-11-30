Write `ApiClient(transport, baseUrl, keys)`, the client the application calls. `transport` is
usually your `RetryingClient`; `keys` supplies new idempotency keys. A trailing `/` of
`baseUrl` is dropped; the URI of a request is `baseUrl + path`.

| Method | Sends |
|---|---|
| `get(path)` | `GET` with `Accept: application/json` and `User-Agent: dojo-client/1.0` (`USER_AGENT`), empty body |
| `post(path, json)` | `POST` with the same two headers, `Content-Type: application/json` and `Idempotency-Key: ` a **new** key from `keys`, the JSON as body |

Because the key is added before the request reaches the retries, every retry of one `POST`
carries the same key, and the server can tell a retry from a second payment.

**`deprecations() -> List<String>`**: warnings, one per endpoint (method and path), the first time
a response of that endpoint announces something, in that order; a copy each time.

| Response headers | Warning |
|---|---|
| `Deprecation: @1780272000` (a Unix time, RFC 9745) | `GET /v1/orders is deprecated since 2026-06-01` (the UTC date) |
| `Deprecation` with any other value (`true`) | `GET /v1/orders is deprecated` |
| … plus a readable `Sunset` HTTP date (RFC 8594) | `…, sunset 2026-12-31` |
| `Sunset` without `Deprecation` | `POST /v1/b ends on 2027-01-01` |
| … plus a `Link` with `rel="deprecation"` | `…; see URL` (that link's URL) |

An unreadable `Sunset` is left out. Header names match whatever their case.

> [!TIP]
> A `LinkedHashMap` keyed by `"METHOD path"` keeps the first warning of each endpoint, in order.

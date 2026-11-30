Write `CachingClient(transport, clock)`: a private cache (one user's, like a browser's), keyed by
the request URI.

**Storing.** A `GET` answered `200` is stored, unless its `Cache-Control` says `no-store`. Its
freshness lifetime is `max-age` minus its `Age` header (never below zero), or zero with
`no-cache` or without `max-age`. A response with a zero lifetime and no `ETag` is useless and is
not stored. Any other status for a `GET` drops what was stored for that URI.

**Serving a `GET`.**

| Stored response | Does |
|---|---|
| fresh: now is before stored time + lifetime | returned without calling the server |
| stale, with an `ETag` | sent with `If-None-Match: ETAG`; a `304` means it is still good: return the stored response with the 304's headers merged in (replacing those of the same name) and store it again from now; a `200` replaces it |
| stale, without an `ETag`, or nothing stored | sent as it is |

**Writes.** Any other method goes straight to the server; a `2xx` (or `404`) answer drops what was
stored for that URI, because the resource has changed.

> [!TIP]
> Parse `Cache-Control` as a comma-separated list of directives: `no-cache` is not the same as
> `no-store`, and `max-age=600` may sit next to them.

Add `etagOf(html)` (a strong ETag: `"` + the first 16 hex characters of the SHA-256 of the HTML
+ `"`) and `createSite(isr, secret) -> Server`, on `node:http` alone. The caller calls
`listen()`.

| Request | Answer |
|---|---|
| `GET` or `HEAD` of a path, page found | `200`, `content-type: text/html; charset=utf-8`, `cache-control: public, s-maxage=N, stale-while-revalidate=10N` (`N` is the Isr's `revalidateSeconds`), `etag`, `x-cache` with the Isr's `MISS`, `HIT` or `STALE`, and the HTML (no body for `HEAD`) |
| the same with `If-None-Match` equal to the page's ETag | `304` with the same headers and no body |
| a path the Isr does not know | `404`, `text/html; charset=utf-8`, body `<h1>Not found</h1>` and a newline |
| `POST /api/revalidate?tag=TAG` with `x-revalidate-secret` equal to `secret` | `200` JSON `{"revalidated": N}` from `revalidateTag` |
| the hook without the right secret | `401` JSON `{"error": "unauthorized"}` (checked before the tag) |
| the hook without a tag | `400` JSON `{"error": "tag is required"}` |
| another method on the hook | `405` with `allow: POST` |
| another method on a page | `405` with `allow: GET, HEAD` |
| a render that fails | `500` |

> [!TIP]
> `s-maxage` speaks to shared caches (a CDN) only; `stale-while-revalidate` lets them do what your
> `Isr` does, one layer further out.

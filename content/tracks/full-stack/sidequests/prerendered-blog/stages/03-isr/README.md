Add incremental regeneration: `class Isr` with `constructor(render, now, revalidateSeconds)`.
`render(path)` resolves to `{ html, tags }` or `null` for a page that does not exist; `now()` is
the time in milliseconds. Export the types `Rendered`, `Renderer` and
`Served = { status: 200 | 404; html: string; cache: "MISS" | "HIT" | "STALE" }`.

`get(path) -> Promise<Served>`:

| Case | Does |
|---|---|
| nothing cached | awaits a render: `null` is a `404` with `html: ""`, not cached; otherwise the page is cached from `now()` and served as `MISS`. Requests for the same path while that render runs share it. A failed render rejects, and nothing is cached |
| cached and fresh: not marked stale and `now()` before render time + `revalidateSeconds` | served from the cache, `HIT` |
| cached but stale | served from the cache **at once**, `STALE`, and one background render started for that path unless one is already running. When it succeeds, the cache holds the new page from that moment; when it resolves `null`, the page is dropped; when it fails, the old page stays, still stale |

Also:

- `revalidateTag(tag) -> number` marks every cached page with that tag as stale and returns how
  many there were.
- `settled() -> Promise<void>` resolves once no background render is running (the tests and the
  server's own tests use it).
- `revalidateSeconds` is a public, read-only property.

> [!TIP]
> Keep two maps of promises: first renders, which callers await, and background renders, which
> nobody awaits except `settled()`. A background promise must never reject unhandled.

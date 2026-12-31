# Fresh or Stale?

Practice for *Conditional Requests*. There the server answered 304. Now write the client that makes such an answer possible: a small HTTP cache. Write `HttpCache(Server server, Clock clock)` with `Response get(String url)`.

A `Response` has `status`, `headers` (the names in small letters) and `body`. The server gets the URL and a map of request headers.

| What the cache has | What `get` does |
| --- | --- |
| nothing | asks without extra headers |
| a **fresh** copy | returns it. The server hears nothing |
| a **stale** copy with an `etag` | asks with `if-none-match`. A `304` means: return the copy (status 200, the old body) and take the **headers of the 304** over the old ones, so it is fresh again. Every other status is a normal answer |
| a stale copy without an `etag` | asks without extra headers |

`cache-control` of the answer decides. It is a list with commas such as `private, max-age=60`; names have no case:

- `no-store`: never keep it. An older copy of this URL goes away;
- `no-cache`: keep it, but it is stale at once: ask every time;
- `max-age=N`: fresh for N seconds, **minus** the header `age` (the seconds it already spent in another cache on the way). A number that you cannot read counts as 0;
- without any of them: stale at once.

Only answers with status 200 are kept. An answer with another status (not 304) does not touch the copy, except when it is 404 or 410: then the copy goes away.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

Write `paginate(fetchPage, options?)`: every item of every page, in order, as an
`AsyncGenerator<T, CrawlStats, undefined>`. The types are given in `crawler.ts`.

- **Lazy.** Nothing is fetched until the consumer asks for the first item, and the next page
  only once the items of the current one are used up. A consumer that `break`s out of its
  `for await` after item 3 causes no fetch after the page that held it.
- The first fetch is `fetchPage(undefined)`, or `fetchPage(options.start)`; each next one uses
  the page's `next`. A page without `next` is the last. Empty pages are fine.
- When the run ends, the generator **returns** `{ pages, items }`: what a `for await` loop
  ignores and `next()` gives as `{ done: true, value }`.
- `maxPages` (a positive integer) stops after that many pages.
- **Arguments are checked at the call.** A generator function runs none of its body until the
  first `next()`, so `paginate(api, { maxPages: 0 })` would only fail later, far from the bug.
  Make `paginate` an ordinary function that checks, throws `RangeError`, then returns the
  generator.
- A cursor that comes back (a buggy API sending `a, b, a...`) is an `Error` with the message
  `cursor repeated: a`, not an endless loop. A failed fetch rejects the `next()` that needed it.

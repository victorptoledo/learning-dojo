Write `Pages`, two static methods for collections paged with `Link` headers (RFC 8288).

**`next(linkHeader, base) -> Optional<String>`**: the URL of the link whose `rel` includes `next`.

- A header holds links separated by commas: `<URL>; param; param`.
- `rel` may be quoted or not, in any case (`rel="next"`, `REL=next`), and may list several
  types separated by spaces (`rel="next last"`); `nextpage` is not `next`.
- The URL may be relative (`</v2/events?cursor=def>`): resolve it against `base` with
  `URI.resolve`.

**`all(transport, firstUri, maxPages) -> List<String>`**: the bodies of the pages, in order.
`GET` the first URI, then each `next` link, until a page has none or `maxPages` pages were
read (then stop quietly). Mistakes stop the walk:

| Case | `IllegalStateException` |
|---|---|
| a `next` link to a URI already fetched | `pagination loop at URI` |
| a page that is not `200` | `page N failed with STATUS` (`N` counts from 1) |

`maxPages` below 1 is an `IllegalArgumentException`.

> [!TIP]
> `all` takes any `Transport`: give it the retries and the cache stacked together, and each page
> is retried and cached for free.

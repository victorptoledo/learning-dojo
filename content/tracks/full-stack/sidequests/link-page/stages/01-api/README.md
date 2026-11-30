Write `createApp()` in `links.ts`: a `node:http` server (the tests call `listen`) that keeps
one page in memory. Each server has its own page, which starts as
`{ "title": "My links", "links": [] }`.

| Request | Answer |
|---|---|
| `GET /api/page` | `200` and the page: `{ title, links: [{ id, title, url, clicks }] }` |
| `PUT /api/page` with `{ title, links: [{ id?, title, url }] }` | `200` and the new page. Texts are trimmed. A link with an `id` of the page keeps its `clicks`; a link without one is new: a new id (never reused) and `0` clicks. Links left out are removed. The order is the order sent |
| `POST /api/clicks` with `{ id }` | `204` with no body, and one more click on that link; `404` when the page has no such link |
| another method on those paths | `405` with an `Allow` header |
| any other path | `404` |

Every error is a problem detail: `content-type: application/problem+json` and at least
`{ type, title, status }`. A body that is not JSON is `400`.

## Validation of `PUT`, all at once

A `400` problem with `errors: [{ pointer, detail }]`, where `pointer` is a JSON Pointer into
the body, in this order: `/title` (1 to 60 characters after trimming), `/links` (a list of at
most 20), then for each link `N`: `/links/N/id` (when given, an id of the page, and not twice),
`/links/N/title` (1 to 80 characters) and `/links/N/url` (an absolute `http` or `https` URL).
A body that is not an object gives one error with the pointer `""`. When there is any error,
nothing is saved.

> [!TIP]
> Validate into a list of errors first and save only when it is empty: that is the whole
> difference between "all at once" and "one at a time".

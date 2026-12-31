# The Status Desk (TypeScript)

Before designing whole APIs, get the vocabulary right: which methods are safe and idempotent,
and which status code each situation deserves. Write the method rules in `methods.ts` and a
small in-memory articles API in `articlesApi.ts`. `Method`, `Request` (`method`, `path` and the
optional `token`, `body` and `ifMatch`) and `Response` (`status`, `headers`, `body`, `""` when
there is none) are given.

**`methods.ts`**

- `isSafe(method)`: `GET`, `HEAD` and `OPTIONS`.
- `isIdempotent(method)`: every method except `POST` and `PATCH`.
- `mayRetry(method, hasIdempotencyKey)`: idempotent, or carrying an `Idempotency-Key`.

**`ArticlesApi.handle(request)`**: articles have an id, a title and a version starting at 1;
their `ETag` is `"v<version>"` (with the quotes). `seed(id, title)` stores one directly.

Check these in order; the first that applies decides the answer:

| Check | Answer |
| --- | --- |
| the path is not `/articles` or `/articles/{id}` (id: digits, no leading zero) | `404` |
| the token is not `reader` or `writer` (or there is none) | `401` with `WWW-Authenticate: Bearer` |
| the method is not allowed on that path | `405` with `Allow` |
| `OPTIONS` | `204` with `Allow` |
| a `reader` sends a method that is not safe | `403` |
| the article does not exist (any method but `PUT`) | `404` |
| `If-Match` is given and is not the article's current `ETag` (or there is no article) | `412` |
| a title (`POST`, `PUT`, `PATCH`) is missing, blank, or over 80 characters after trimming | `422` |
| another article already has that title, ignoring case | `409` |

`Allow` is `GET, HEAD, POST, OPTIONS` on `/articles` and
`GET, HEAD, PUT, PATCH, DELETE, OPTIONS` on `/articles/{id}`.

Then, when nothing failed:

| Request | Answer |
| --- | --- |
| `GET /articles` | `200`, body: the ids in ascending order joined with commas, such as `1,2,10` |
| `GET /articles/{id}` | `200`, `ETag`, body: the title |
| `HEAD` | as `GET`, with an empty body |
| `POST /articles` | creates the next id (one more than the highest id ever stored): `201` with `Location: /articles/{id}`, `ETag` and the title as body |
| `PUT /articles/{id}` | replaces the title and adds 1 to the version: `200`, `ETag`, title; or, if it did not exist, creates it with that id: `201`, `Location`, `ETag`, title |
| `PATCH /articles/{id}` | as `PUT` on an existing article |
| `DELETE /articles/{id}` | removes it: `204` |

Titles are stored trimmed.

Two tests are visible in `tests/articlesApi.test.ts`; the others are hidden. Run them with
`npm test`.

# Hello, HTTP (TypeScript)

`ArticleStore` (two articles in memory) and the types are in `articles.ts`, and `http.ts` is a
small router on `node:http`. Write `createApi` in `api.ts`. An article's **ETag** is its
version in quotes: version 1 → `"v1"`.

## GET /articles/{id}

- `200` with the article as JSON, the header `ETag: "v1"` and `Cache-Control: max-age=60`.
- If the request has `If-None-Match` equal to the current ETag: **`304 Not Modified`**, with
  the `ETag` header and **no body**. The client keeps using its cached copy.
- Unknown id: `404`.
- `HEAD /articles/{id}` must answer the same headers without a body. The router does this for
  you for every `GET` route, and Node drops the body. The test checks the headers.

## PUT /articles/{id} (JSON body `{"title": "...", "body": "..."}`)

- Saves a new version (`store.update`) and answers `200` with the new article and its new
  `ETag`.
- If the request has `If-Match` and it is **not** the current ETag:
  **`412 Precondition Failed`** and nothing changes. This stops a client from overwriting a
  change it has not seen.
- Unknown id: `404`. Only `application/json` bodies are accepted: anything else is
  **`415 Unsupported Media Type`**. The router does not look at the `Content-Type`, so check it
  yourself. It may carry a parameter, as in `application/json; charset=utf-8`.

## Not supported

`DELETE /articles/1` must be `405 Method Not Allowed` with an `Allow` header. The router does
that when the path exists but no route takes the method: just do not write a `DELETE` route.

> Tip: a handler gets `{ params, headers, body }` and returns `{ status, headers, body }`.
> Header names of a request are in lower case: `headers["if-none-match"]`. Throwing an
> `HttpError(404, "...")` ends the request, and `parseUpdate(readJson(request))` is the new
> content.

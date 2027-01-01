# Hello, HTTP (C#)

`ArticleStore` (two articles in memory) and the records are written. Write `ArticlesApi.Build`
with ASP.NET Core minimal APIs. An article's **ETag** is its version in quotes: version 1 →
`"v1"`.

## GET /articles/{id}

- `200` with the article as JSON, the header `ETag: "v1"` and `Cache-Control: max-age=60`.
- If the request has `If-None-Match` equal to the current ETag: **`304 Not Modified`**, with
  the `ETag` header and **no body**. The client keeps using its cached copy.
- Unknown id: `404`.
- `HEAD /articles/{id}` must answer the same headers without a body. `MapGet` does not do this
  for you: map both methods to the same handler, and the server drops the body. The test checks
  the headers.

## PUT /articles/{id} (JSON body `{"title": "...", "body": "..."}`)

- Saves a new version (`store.Update`) and answers `200` with the new article and its new
  `ETag`.
- If the request has `If-Match` and it is **not** the current ETag:
  **`412 Precondition Failed`** and nothing changes. This stops a client from overwriting a
  change it has not seen.
- Unknown id: `404`. Only `application/json` bodies are accepted: anything else is
  **`415 Unsupported Media Type`**. ASP.NET Core answers the 415 as soon as the handler takes a
  JSON body.

## Not supported

`DELETE /articles/1` must be `405 Method Not Allowed` with an `Allow` header. ASP.NET Core does
that when the path exists but no route takes the method: just do not write a `DELETE` route.

> Tip: `app.MapMethods(path, ["GET", "HEAD"], handler)` maps several methods. A parameter
> `HttpContext context` gives the request and the response:
> `context.Request.Headers.IfNoneMatch`, `context.Response.Headers.ETag` and
> `context.Response.Headers.CacheControl`. A header that is not there is equal to `""`.
> `Results.StatusCode(304)` has no body.

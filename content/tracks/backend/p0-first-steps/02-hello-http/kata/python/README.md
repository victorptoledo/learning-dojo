# Hello, HTTP (Python)

`ArticleStore` (two articles in memory) and the models are in `articles.py`. Write `create_app`
in `api.py` with FastAPI. An article's **ETag** is its version in quotes: version 1 → `"v1"`.

## GET /articles/{id}

- `200` with the article as JSON, the header `ETag: "v1"` and `Cache-Control: max-age=60`.
- If the request has `If-None-Match` equal to the current ETag: **`304 Not Modified`**, with
  the `ETag` header and **no body**. The client keeps using its cached copy.
- Unknown id: `404`.
- `HEAD /articles/{id}` must answer the same headers without a body. FastAPI does not do this
  for you: register the same function for both methods, and the server drops the body. The test
  checks the headers.

## PUT /articles/{id} (JSON body `{"title": "...", "body": "..."}`)

- Saves a new version (`store.update`) and answers `200` with the new article and its new
  `ETag`.
- If the request has `If-Match` and it is **not** the current ETag:
  **`412 Precondition Failed`** and nothing changes. This stops a client from overwriting a
  change it has not seen.
- Unknown id: `404`. Only `application/json` bodies are accepted: anything else is
  **`415 Unsupported Media Type`**. FastAPI would answer 422 to such a body, so check the
  `Content-Type` in a dependency: dependencies run before the body is validated.

## Not supported

`DELETE /articles/1` must be `405 Method Not Allowed` with an `Allow` header. FastAPI does that
when the path exists but no route takes the method: just do not write a `DELETE` route.

> Tip: a parameter `if_none_match: Annotated[str | None, Header()] = None` is the header
> `If-None-Match`. A parameter `response: Response` lets you set headers on a normal answer,
> and returning a `Response(status_code=304, headers=...)` replaces it.
> `raise HTTPException(404)` ends the request. `@app.api_route(path, methods=[...])` registers
> several methods.

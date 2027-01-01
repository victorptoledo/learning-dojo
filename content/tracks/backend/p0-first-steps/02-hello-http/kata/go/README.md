# Hello, HTTP (Go)

`Store` (two articles in memory) and the types are in `articles.go`, and `json.go` reads and
writes JSON bodies. Write `NewHandler` in `api.go` with `net/http`. An article's **ETag** is
its version in quotes: version 1 → `"v1"`.

## GET /articles/{id}

- `200` with the article as JSON, the header `ETag: "v1"` and `Cache-Control: max-age=60`.
- If the request has `If-None-Match` equal to the current ETag: **`304 Not Modified`**, with
  the `ETag` header and **no body**. The client keeps using its cached copy.
- Unknown id: `404`.
- `HEAD /articles/{id}` must answer the same headers without a body. A `"GET /articles/{id}"`
  pattern also matches `HEAD`, and the server drops the body. The test checks the headers.

## PUT /articles/{id} (JSON body `{"title": "...", "body": "..."}`)

- Saves a new version (`store.Update`) and answers `200` with the new article and its new
  `ETag`.
- If the request has `If-Match` and it is **not** the current ETag:
  **`412 Precondition Failed`** and nothing changes. This stops a client from overwriting a
  change it has not seen.
- Unknown id: `404`. Only `application/json` bodies are accepted: anything else is
  **`415 Unsupported Media Type`**. `net/http` does not look at the `Content-Type`, so check it
  yourself. It may carry a parameter, as in `application/json; charset=utf-8`.

## Not supported

`DELETE /articles/1` must be `405 Method Not Allowed` with an `Allow` header. `http.ServeMux`
does that when the path exists but no route takes the method: just do not write a `DELETE`
route.

> Tip: `r.PathValue("id")` is the id in the path, `r.Header.Get("If-None-Match")` is a header
> (or `""`), and `w.Header().Set(...)` must come before the status is written. `http.Error`
> answers with an error, `w.WriteHeader(http.StatusNotModified)` with a status alone, and
> `mime.ParseMediaType` splits a `Content-Type` from its parameters.

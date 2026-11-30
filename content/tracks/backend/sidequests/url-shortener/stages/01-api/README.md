Write the `shortener` package (module `dojo/shortener`, at the top of the folder) and the
command in `cmd/shortener`.

## The package

```go
// Open loads the links kept in dataFile (creating the file when it does not exist) and
// returns the service. Short links are baseURL + "/" + code.
func Open(dataFile, baseURL string) (*Service, error)

func (s *Service) ServeHTTP(w http.ResponseWriter, r *http.Request) // *Service is an http.Handler
func (s *Service) Close() error
```

| Request | Answer |
|---|---|
| `POST /links` with `{"url": "https://..."}` | `201 Created`, `Location: <short_url>` and `{"code": "...", "url": "...", "short_url": "..."}` as `application/json` |
| the same `POST` for a URL already shortened | `200 OK` and the same body: one code per URL |
| `POST /links` with a body that is not that JSON, or a URL that is not absolute `http`/`https` with a host, or longer than 2048 characters | `400 Bad Request` and `{"error": "..."}` as `application/json` |
| any other method on `/links` | `405 Method Not Allowed` with `Allow: POST` |
| `GET /<code>` | `301 Moved Permanently` with `Location: <url>` |
| `GET /<code>` for an unknown code | `404 Not Found` |
| `GET /healthz` | `200 OK` and `{"status": "ok"}` |

A code is 7 characters from `A-Z`, `a-z` and `0-9`, and two URLs never share one. Requests can
arrive at the same time (the tests run them under the race detector).

### Keeping the links

Every new link is appended to `dataFile` as one JSON line (`{"code":"...","url":"..."}`) and
written before the answer goes out, so a link that got a `201` survives a crash. `Open` reads
the file back: after `Close` and `Open` on the same file, every link still resolves and gets
the same code. A process killed in the middle of a write can leave a last line with no line
end: `Open` ignores that line (the link was never confirmed) and the next link starts on a
line of its own. Any other line that is not valid JSON is an error from `Open`.

## The command

`cmd/shortener/main.go` serves the package, configured by the environment:

| Variable | Default |
|---|---|
| `PORT` | `8080` |
| `DATA_FILE` | `/data/links.jsonl` |
| `BASE_URL` | `http://localhost:<PORT>` |

`shortener -healthcheck` does not serve: it calls `GET http://127.0.0.1:<PORT>/healthz` with a
2-second timeout and exits `0` on a `200`, `1` otherwise. Stage 3 uses it as the image's health
check, because the image will have no shell, `curl` or `wget`.

> [!TIP]
> `crypto/rand` and a loop that retries on a clash give the codes. Open the file with
> `os.O_APPEND|os.O_CREATE|os.O_WRONLY` and call `Sync` after each write; a `sync.RWMutex`
> keeps the two maps (code to URL, URL to code) consistent.

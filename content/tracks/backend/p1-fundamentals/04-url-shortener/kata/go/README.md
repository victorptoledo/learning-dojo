# URL Shortener (Go)

The types and the errors are in `links.go`, and `respond.go` writes JSON and problem details.
You write `Shortener` (the rules, with the links in memory) in `shortener.go`, and `NewHandler`
in `api.go`.

## Endpoints

| Request | Answer |
| --- | --- |
| `POST /links` `{"url": "...", "code": "optional"}` | `201`, `Location: /links/{code}`, `{"code", "url", "clicks": 0}` |
| `GET /{code}` | **`302 Found`** with `Location:` the target url, and one more click |
| `GET /links/{code}` | `200`, the link with its click count |
| `GET /links/top?limit=10` | `200`, the most clicked links first; ties by code; `limit` is 1 to 100 and 10 by default, anything else is 400 |

## Rules

- The url must be an **absolute `http` or `https` url** with a host. Anything else (`ftp:`,
  `javascript:`, a relative path, garbage, missing) is `ErrInvalidURL` (400). A redirect to
  `javascript:` is how short links get abused.
- A custom code is 3 to 20 letters, digits or dashes (`ErrInvalidCode`, 400) and must be free
  (`ErrCodeTaken`, 409). Without one, generate **7 random letters or digits** with
  `crypto/rand`, trying again in the unlikely case it is taken. An ordinary pseudo-random
  generator is predictable: whoever sees a few codes can guess the next ones.
- Unknown codes are `ErrNotFound` (404).
- **Clicks must not be lost.** A hundred concurrent redirects must count a hundred. Every
  request runs in its own goroutine, and reading the count, adding one and storing it loses
  updates when two of them interleave: make the three steps one, under a mutex. The same is
  true for "is this code free?" followed by "take it".

With the links in a database, the count is one statement:
`update links set clicks = clicks + 1 where code = ?`. It also tells you (0 rows) when the code
does not exist. A **unique** index on `code` is what refuses a code that is taken.

> Tip: `url.Parse` gives the `Scheme` and the `Host`, and the `String()` of its result is the
> url with everything odd escaped: store that one. `rand.Text()` of `crypto/rand` is a random
> text of letters and digits, longer than you need. `http.Redirect` sends the 302. In the
> patterns of `http.ServeMux` the most specific one wins, so `/links/top` is not taken for a
> code.

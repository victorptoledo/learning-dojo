# URL Shortener (Python)

The models and the errors are in `links.py`, and `problems.py` turns the errors into problem
details. You write `Shortener` (the rules, with the links in memory) in `shortener.py`, and
`create_app` in `api.py`.

## Endpoints

| Request | Answer |
| --- | --- |
| `POST /links` `{"url": "...", "code": "optional"}` | `201`, `Location: /links/{code}`, `{"code", "url", "clicks": 0}` |
| `GET /{code}` | **`302 Found`** with `Location:` the target url, and one more click |
| `GET /links/{code}` | `200`, the link with its click count |
| `GET /links/top?limit=10` | `200`, the most clicked links first; ties by code; `limit` is 1 to 100 and 10 by default, anything else is 400 |

## Rules

- The url must be an **absolute `http` or `https` url** with a host. Anything else (`ftp:`,
  `javascript:`, a relative path, garbage, missing) is `InvalidUrl` (400). A redirect to
  `javascript:` is how short links get abused.
- A custom code is 3 to 20 letters, digits or dashes (`InvalidCode`, 400) and must be free
  (`CodeTaken`, 409). Without one, generate **7 random letters or digits** with `secrets`,
  trying again in the unlikely case it is taken. An ordinary pseudo-random generator is
  predictable: whoever sees a few codes can guess the next ones.
- Unknown codes are `LinkNotFound` (404).
- **Clicks must not be lost.** A hundred concurrent redirects must count a hundred. FastAPI
  runs these endpoints in several threads, and reading the count, adding one and storing it
  loses updates when two of them interleave: make the three steps one, under a lock. The same
  is true for "is this code free?" followed by "take it".

With the links in a database, the count is one statement:
`update links set clicks = clicks + 1 where code = ?`. It also tells you (0 rows) when the code
does not exist. A **unique** index on `code` is what refuses a code that is taken.

> Tip: `urllib.parse.urlsplit(url)` gives the `scheme` and the `hostname`; it raises
> `ValueError` on some garbage but lets spaces through.
> `RedirectResponse(url, status_code=302)` redirects (its default is 307). Declare `/links/top`
> before `/links/{code}`, so it is not taken for a code. The starter turns off the pages that
> FastAPI adds (`/docs`, for example): they would hide the code `docs`.

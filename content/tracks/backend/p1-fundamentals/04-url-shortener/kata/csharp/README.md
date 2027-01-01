# URL Shortener (C#)

The records, `LinkException` and `ApiProblems` (problem details) are written. You write
`Shortener` (the rules, with the links in memory) and `LinksApi.Build`.

## Endpoints

| Request | Answer |
| --- | --- |
| `POST /links` `{"url": "...", "code": "optional"}` | `201`, `Location: /links/{code}`, `{"code", "url", "clicks": 0}` |
| `GET /{code}` | **`302 Found`** with `Location:` the target url, and one more click |
| `GET /links/{code}` | `200`, the link with its click count |
| `GET /links/top?limit=10` | `200`, the most clicked links first; ties by code; `limit` is 1 to 100 and 10 by default, anything else is 400 |

## Rules

- The url must be an **absolute `http` or `https` url** with a host. Anything else (`ftp:`,
  `javascript:`, a relative path, garbage, missing) is `LinkException.InvalidUrl` (400). A
  redirect to `javascript:` is how short links get abused.
- A custom code is 3 to 20 letters, digits or dashes (`LinkException.InvalidCode`, 400) and
  must be free (`LinkException.CodeTaken`, 409). Without one, generate **7 random letters or
  digits** with `RandomNumberGenerator`, trying again in the unlikely case it is taken. An
  ordinary pseudo-random generator is predictable: whoever sees a few codes can guess the next
  ones.
- Unknown codes are `LinkException.NotFound` (404).
- **Clicks must not be lost.** A hundred concurrent redirects must count a hundred. Requests
  run in several threads, and reading the count, adding one and storing it loses updates when
  two of them interleave: make the three steps one, under a lock. The same is true for "is this
  code free?" followed by "take it".

With the links in a database, the count is one statement:
`update links set clicks = clicks + 1 where code = ?`. It also tells you (0 rows) when the code
does not exist. A **unique** index on `code` is what refuses a code that is taken.

> Tip: `Uri.TryCreate(text, UriKind.Absolute, out var uri)` is false on garbage. Look at
> `uri.Scheme` too: on Linux, `/relative/path` is an absolute `file:` uri. `uri.AbsoluteUri` is
> the url with everything odd escaped: store that one.
> `RandomNumberGenerator.GetString(choices, length)` is a random text, and
> `Results.Redirect(url)` answers 302.

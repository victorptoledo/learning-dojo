# URL Shortener (TypeScript)

The types and the errors are in `links.ts`, `problems.ts` turns the errors into problem
details, and `http.ts` is a small router. You write `Shortener` (the rules, with the links in
memory) in `shortener.ts`, and `createApi` in `api.ts`.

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
  (`CodeTaken`, 409). Without one, generate **7 random letters or digits** with `node:crypto`,
  trying again in the unlikely case it is taken. An ordinary pseudo-random generator is
  predictable: whoever sees a few codes can guess the next ones.
- Unknown codes are `LinkNotFound` (404).
- **Clicks must not be lost.** A hundred concurrent redirects must count a hundred. JavaScript
  runs one function at a time, so a count changed in one synchronous step is safe; an `await`
  between reading it and storing it would lose updates. The same is true for "is this code
  free?" followed by "take it".

With the links in a database, the count is one statement:
`update links set clicks = clicks + 1 where code = ?`. It also tells you (0 rows) when the code
does not exist. A **unique** index on `code` is what refuses a code that is taken.

> Tip: `URL.parse(text)` is `null` on garbage, and its `href` is the url with everything odd
> escaped: store that one. `crypto.randomInt(n)` is a random number below n. Add the route
> `/links/top` before `/links/:code`, so it is not taken for a code.

# Short Links

Practice for *Notes API*. A link shortener with `node:http` and nothing else. Write `createApp(newCode)` in `app.ts`. It
returns an `http.Server` that is not listening yet, with its own links in memory.

| Method and path | Answer |
| --- | --- |
| `POST /` with a web address as a plain text body | **201** with `/<code>\n` as text, and the same path in the header `Location` |
| `GET /<code>` | **302** with the address in `Location` and no body |
| `HEAD /<code>` | the same as `GET` |
| `GET /<code>` for an unknown code | **404** with `not found\n` |
| `POST /` when the body is not a web address | **400** with `not a web address\n` |
| any other method on `/` or on `/<code>` | **405** with `method not allowed\n` and the header `Allow`: `POST` for `/`, `GET, HEAD` for the others |

- `newCode()` gives a new code. The tests pass their own function; `server.ts` uses random letters.
- Trim the body before you check it. `URL.canParse(text)` says if it is an address, and the protocol must be `http:` or
  `https:`. A shortener that accepts `javascript:` helps attackers.
- Send the address on in its normal form: `new URL(text).href`.
- Text answers have `content-type: text/plain; charset=utf-8`.
- The path is `new URL(req.url, "http://x").pathname`, so that `/abc?from=mail` still finds `abc`.

A 302 is a temporary redirect. With 301 the browser would remember it and never ask you again.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

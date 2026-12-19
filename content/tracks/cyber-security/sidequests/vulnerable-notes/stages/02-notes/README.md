Three holes in the notes themselves.

- **Broken object-level authorization (IDOR).** `GET /notes/{id}` returns any note to any
  logged-in user: count from 1 and read everyone's. A note that is not yours must answer
  `404`, exactly like a note that does not exist, so ids do not even confirm what exists.
  `/notes/{id}/page` goes through the same check.
- **SQL injection in search.** `GET /notes?q=` pastes `q` into the SQL. Bind it. The search
  matches the title **literally**: `%`, `_` and `\` in `q` are ordinary characters (escape them
  and use `LIKE ? ESCAPE '\'`), and an empty `q` lists all your notes.
- **Stored XSS.** `/notes/{id}/page` pastes the title and body into HTML: a note titled
  `<img src=x onerror=...>` runs in the browser of whoever opens it. Encode both with
  `html.escape` (quotes too), then turn each newline of the body into `<br>`.

Serve the flags with FastAPI. In `flagship/service.py`, write
`create_app(path, *, admin_token) -> FastAPI`; an empty token raises `ValueError`.

- The flags file is read in the app's **lifespan**: a bad file stops the start-up.
- `GET /flags/{key}`: the decision as `{"key", "variant", "value", "reason"}`, with the query
  parameters as the context (a value of digits becomes an `int`, as in the command, except
  `user`, which stays a string). An unknown key is 404 `{"detail": "unknown flag"}`.
- `GET /flags`: every decision for that context, keyed and sorted by flag key.
- `GET /config`: `{"flags": [sorted keys]}` with `ETag: "<first 16 hex characters of the
  SHA-256 of the file's bytes>"` (quotes included) and `Cache-Control: no-cache`. A request whose
  `If-None-Match` lists that tag (one tag or several separated by commas) gets 304 with no body.
- `POST /admin/reload` with `Authorization: Bearer <admin_token>` reads the file again and
  answers `{"flags": <count>, "changed": <did the ETag change>}`. A missing or wrong token is
  401 with `WWW-Authenticate: Bearer`; compare with `hmac.compare_digest`, so the time it
  takes does not tell an attacker how much of the token was right. A file with problems is 422
  `{"detail": "invalid flags", "problems": [...]}` and a file that cannot be read is 503:
  either way the **old flags keep serving**.

Replace the whole set of flags in one assignment (an immutable snapshot of flags and ETag on
`app.state`): a request never sees half of an old file and half of a new one.

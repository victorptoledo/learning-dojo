# Ping Service

Practice for *Checkpoint 5*. Write `ping.py`, a very small service with the three habits of a
production one.

**`load_settings(env) -> Settings`** reads a mapping such as `os.environ`. `Settings` is a
Pydantic model, already written: `API_TOKEN` is required and not empty, and `LOG_LEVEL` is one of
`DEBUG`, `INFO`, `WARNING`, `ERROR` (default `INFO`). When something is wrong, raise
`SettingsError` with the names of **all** the bad variables in alphabetical order, such as
`invalid settings: API_TOKEN, LOG_LEVEL`. The message never contains a value, and the error has
no chained cause or context to show one (`raise ... from None`).

**`JsonFormatter`** is a `logging.Formatter` that turns a record into **one line** of JSON with
`level`, `logger` and `message` (with its `%s` arguments applied), plus `exc`, the formatted
traceback, when the record has `exc_info`.

**`create_app(settings, check)`** returns a FastAPI app. `check` is a function that returns
`True` when the service can work.

| Request | Response |
| --- | --- |
| `GET /health` | `200 {"status": "ok"}` when `check()` is true; `503 {"status": "unavailable"}` when it is false **or raises** |
| `GET /ping` with the header `Authorization: Bearer <token>` | `200 {"reply": "pong"}` |
| `GET /ping` without it, or with another token | `401 {"detail": "invalid token"}` |

Tools: `ValidationError.errors()` (its `loc` holds the variable's name), `SecretStr`,
`record.getMessage()`, `self.formatException(...)`, `Header`, `HTTPException`, `JSONResponse`,
`secrets.compare_digest`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

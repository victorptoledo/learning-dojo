# Telemetry for the Shop

Write `telemetry.py`. Given (do not edit): `metrics.py`, a minimal recorder with
`add(name, amount, **labels)` and `observe(name, seconds, **labels)`.

```python
telemetry = Telemetry("shop", ["/pay", "/orders/{id}"], metrics, clock, write)
response = telemetry.handle(request, handler)
```

A **request** is a dict with `method`, `path` and `headers` (a dict). A **handler** is a function
`handler(request, event)` that returns a dict with at least `status`. `clock()` returns seconds as a
float, and `write(line)` receives one line of text.

## `route_of(path, templates)`

The first template that matches the path, ignoring a query string (`?...`). A `{placeholder}`
matches exactly one non-empty segment. A path that matches nothing gives `"other"`, so strangers
scanning your server cannot create series.

## `redact(value)`

A copy with secrets hidden, at any depth of dicts and lists. The original does not change.

- The value of a key that, in lower case, contains `password`, `token`, `secret`, `authorization`
  or `cookie` becomes `"[redacted]"`, whatever it was.
- In every other text, `Bearer <something>` becomes `Bearer [redacted]`, and the value of a query
  parameter named `token` or `key` is replaced too: `/a?key=123&x=1` gives `/a?key=[redacted]&x=1`.

## `Telemetry.handle(request, handler)`

Calls the handler and returns its response. The handler gets an `Event`, whose method
`add(**fields)` attaches fields to this request's event.

**Metrics**, with the labels `method`, `route` and `code` (text) for the first two:

- `http_requests_total`, a counter;
- `http_request_duration_seconds`, a histogram of the seconds the handler took;
- `http_requests_in_flight`, a gauge with no labels: up when the request starts, down when it ends.

**One event**, a single line of JSON passed to `write`, with `service`, `level`, `msg` (always
`"request"`), `method`, `path`, `route`, `status`, `duration_ms` (rounded to 1 decimal), `trace_id`
(the second part of the `traceparent` header, split by `-`, or `null` without the header), and
whatever the handler added. A field added by the handler never replaces one of these. The whole
event goes through `redact`. The level is `error` for a status of 500 or more, `info` otherwise.

**When the handler raises:** the status is 500, the event also has `error` with the name of the
exception's type, and the exception reaches the caller unchanged. The gauge goes down in every case.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.

# Trace Context

Write `tracer.py`.

## Headers

`Context(trace_id, span_id, sampled)` is given: ids are lower-case hex text (32 and 16 digits).

- `parse(header)` reads a `traceparent` value and returns a `Context`, or `None` when it is not valid.
  The form is `version-traceid-spanid-flags`: 2, 32, 16 and 2 **lower-case** hex digits. Version
  `ff` and ids made only of zeros are invalid. Version `00` has exactly four parts; a higher version
  may have more, separated by `-`, and you ignore them. `sampled` is the lowest bit of the flags, so
  `03` is sampled.
- `extract(headers)` finds `traceparent` in a dict **ignoring the case of the key**, and parses it.
  Missing or invalid gives `None`: a bad header must never break the request.
- `inject(context, headers)` sets `headers["traceparent"]` with version `00`. The context may be a
  `Context` or a `Span`.

## `Tracer(clock, new_id, export)`

`clock()` returns the time, `new_id(size)` a random hex id of `size` bytes, and `export(span)` receives each
span when it **ends**.

`tracer.span(name, kind="INTERNAL", parent=None, links=(), **attributes)` is used in a `with` block and gives
a `Span`:

- With a `parent` (a `Context` or a `Span`) it continues that trace. Without one, the parent is the **current
  span** of this task. Without that either, it is a root with a new trace ID, and is sampled.
- Inside the block, it is the current span. After it, the previous one is current again, whatever happened.
- `sampled` is inherited. A span that is not sampled works the same, but is **not exported**.
- If the block raises, `status` becomes `"ERROR"`, the span gets the event `("exception",
  {"type": ..., "message": ...})` with the exception's type name and text, and the exception goes on. The
  status is otherwise `"UNSET"`, unless the code set it.

`current()` returns the current span, or `None`. Two asyncio tasks at the same time must each see their
own.

A `Span` has `name`, `kind`, `trace_id`, `span_id`, `parent_id` (or `None`), `sampled`, `start`, `end`
(`None` until it ends), `attributes` (a dict), `events` (a list of `(name, attributes)`), `links` (a list of
`Context`) and `status`.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.

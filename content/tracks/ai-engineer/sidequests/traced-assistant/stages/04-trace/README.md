Add tracing, in the spirit of OpenTelemetry.

| Name | Does |
| --- | --- |
| `Span` | a dataclass: `trace_id`, `span_id`, `parent_id`, `name`, `start`, `end`, `status` (`"ok"` or `"error"`), `attrs` (a dict), and a `duration` property (`end - start`, rounded to 6 decimals, `None` while open) |
| `Tracer(clock)` | `.spans` (in start order), `.span(name, **attrs)` (a context manager yielding the span) and `.export()` (a list of dicts with `trace_id`, `span_id`, `parent_id`, `name`, `duration`, `status`, `attrs`) |
| `percentile(values, p)` | nearest rank: the value at position `ceil(p/100 × n)` of the sorted values (at least the first); `None` for no values |
| `latency(spans, name, ps=(50, 95))` | `{p: percentile of the durations of the spans with that name}` |
| `cost_by_tenant(spans)` | the `cost` attributes of the root `ask` spans, summed by their `tenant` attribute, rounded to 6 decimals |

Span ids are `s1`, `s2`... in creation order; a span opened outside any other starts a new
trace, `t1`, `t2`...; a span opened inside another has its parent's trace and `parent_id`.
If the body raises, the span gets `status "error"` and `attrs["error"]` (the exception's class
name), ends anyway, and the exception goes on.

`Assistant(models, retriever, budget, cache, tracer=None)` traces each `ask`:

| Span | Attributes |
| --- | --- |
| `ask` (root) | `tenant`; at the end `cached`, `status`, `cost`, and `model` unless it was a cache hit |
| `retrieve` (child) | `chunks`: how many came back |
| `model` (child, one per call) | `model`, `tokens_in`, `tokens_out`, `cost` |

A cache hit is an `ask` span alone. Without a tracer, `ask` works as before.

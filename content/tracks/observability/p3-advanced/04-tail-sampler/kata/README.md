# Tail Sampler

Write `sampler.py`. A span is a dict with `trace_id` (32 hex digits), `span_id`, `start` and `end` (seconds)
and `status` (`"OK"` or `"ERROR"`), and maybe more.

## Policies

A **policy** is a function from a trace (a list of its spans) to the **probability** of keeping it, from 0 to 1.
These functions build them:

| Function | The policy gives |
| --- | --- |
| `errors()` | 1 if any span has the status `ERROR`, else 0 |
| `slower_than(seconds)` | 1 if the trace lasted `seconds` or more, from its earliest start to its latest end, else 0 |
| `having(key, value, probability=1)` | `probability` if any span has that value under that key, else 0 |
| `baseline(probability)` | always `probability` |

`fraction(trace_id)` turns the **last 13** hex digits of the trace ID into a number from 0 up to, but not
including, 1: their value divided by `16 ** 13`. (A float holds 13 hex digits exactly. With more, the
largest IDs would round up to 1.) A trace is kept when its fraction is **below** its probability.
Two samplers with the same settings therefore keep the same traces.

## `TailSampler(policies, wait, export, max_traces=1000, max_decisions=10000)`

`export(spans, weight)` receives the spans that are kept, in order of arrival.

- `add(span, now)` puts the span with its trace. The wait of a trace starts with its first span.
- `tick(now)` decides every trace that has waited `wait` seconds or more, oldest first. `add` does the same
  before it stores the span.
- The probability of a trace is the **highest** that any policy gives. Its weight is `1 / probability`.
- **Late spans:** a span whose trace was already decided follows that decision. Kept: it is exported at once,
  alone, with the **same weight** as its trace. Dropped: it disappears. The sampler remembers the last
  `max_decisions` decisions. A span of a forgotten trace starts a new one.
- **Full buffer:** when a new trace arrives and `max_traces` are already waiting, the oldest is decided early, on
  what it has, to make room.
- `flush()` decides everything that is waiting, oldest first. Call it when shutting down.
- `stats` is a dict that counts traces: `kept`, `dropped`, and `early` (decided because the buffer was full;
  they also count as kept or dropped).

## `estimate(exported)`

Takes the list of `(spans, weight)` that were exported, one entry per trace, with no late spans, and returns
`{"traces": ..., "error_ratio": ...}`: the estimated number of traces before sampling, and the share with an
error. With nothing exported, both are 0.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.

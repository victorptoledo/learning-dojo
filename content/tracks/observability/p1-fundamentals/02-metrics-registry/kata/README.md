# Metrics Registry

Write `metrics.py`, a small Prometheus client library.

```python
registry = Registry()
paid = registry.counter("payments_total", "Payments made.", ["provider"])
paid.labels(provider="acme").inc()
print(registry.render())
```

## Metrics

`registry.counter(name, help, label_names=(), max_series=1000)`, `registry.gauge(...)` with the same
arguments, and `registry.histogram(name, help, buckets, label_names=(), max_series=1000)`.

They raise `ValueError` when:

- the name does not match `[a-zA-Z_:][a-zA-Z0-9_:]*`, or is already in the registry;
- a counter's name does not end in `_total`;
- a label name does not match `[a-zA-Z_][a-zA-Z0-9_]*`, starts with `__`, or is `le` on a histogram;
- the buckets are empty or not strictly increasing. (Do not pass `+Inf`: it is added for you.)

`metric.labels(**values)` returns the series with those values, creating it the first time. The
names must be exactly the declared ones, or it raises `ValueError`. Values are turned into text with
`str`. A metric without labels has its single series from the start, with the value 0, and offers
the methods below directly: `errors.inc()`.

| Type | Methods |
| --- | --- |
| counter | `inc(amount=1)`; a negative amount raises `ValueError` |
| gauge | `set(value)`, `inc(amount=1)`, `dec(amount=1)` |
| histogram | `observe(value)`; a value equal to a bucket's bound belongs to that bucket |

## Too many series

When a metric already has `max_series` series, a **new** combination of labels does not get one.
It goes to a single extra series in which every label is `__overflow__`. Existing series keep
working. Totals stay right, and memory stays bounded.

## `registry.render()`

The text format, metrics sorted by name, and series sorted by their label values:

```text
# HELP payments_total Payments made.
# TYPE payments_total counter
payments_total{provider="acme"} 1
```

- Labels appear in the declared order. With no labels there are no braces.
- A histogram prints one `_bucket` line per bound with **cumulative** counts, then `le="+Inf"`, then
  `_sum` and `_count`. `le` is the last label.
- Numbers: whole numbers without a decimal point (`1`, not `1.0`), the others as `repr(float)`.
  This applies to `le` too.
- In label values, escape the backslash, the double quote and the line feed. In the help text,
  escape the backslash and the line feed only.
- The text ends with a line feed. An empty registry renders as `""`.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.

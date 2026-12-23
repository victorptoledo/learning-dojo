# Cut the Bill, Keep the Numbers

Write `pipeline.py`. All functions return new data and leave their input alone.

A **series** is a dict: `{"name": ..., "labels": {...}, "value": ...}`. A **span** has `trace_id`, `service`, `name`,
`kind`, `duration` (seconds) and `status`. A **log** has `ts` (seconds), `service`, `level`, `msg` and other fields.

## `span_metrics(spans, bounds)`

RED metrics from spans, as a list of series sorted by name and then by labels (`sorted(labels.items())`). Only
spans of kind `SERVER` and `CONSUMER` count: the others describe the same work from another side. The labels
are `service`, `span_name` and `status`.

- `traces_span_metrics_calls_total`: how many spans.
- `traces_span_metrics_duration_seconds_bucket`: cumulative, with the extra label `le`, which is `str(bound)` for each
  bound and `"+Inf"` for the last.
- `traces_span_metrics_duration_seconds_sum`: the seconds added up.

## `aggregate(series, name, drop, how="sum")`

Removes the labels in `drop` from the series called `name`, and **merges** those that become equal. `how` is `"sum"`,
`"max"` or `"min"`; anything else raises `ValueError`. Series with other names pass unchanged. The merged ones take
the place of the first one of their group.

## `collapse(logs, window, keys=("service", "level", "msg"))`

Repeats become one line. The logs arrive in order of time. Events with the same values in `keys` join the open line of
their group if they come **less than** `window` seconds after that line's `ts`; later than that, they open a new one. A
line is a copy of its first event plus `count` and `last_ts` (the time of the last event that joined). **Errors are never
collapsed**: they pass as they are, with neither field.

## `bill(series, logs, spans, prices)`

`{"metrics": ..., "logs": ..., "traces": ..., "total": ...}`. `prices` has `series` (each series), `log_gb` and
`span_million`. The size of a log is the length in **bytes** of `json.dumps(event, ensure_ascii=False)` in UTF-8, plus 1
for the line feed. A GB is `10 ** 9` bytes.

## `run(telemetry, plan, prices)`

`telemetry` has `series`, `logs` and `spans`. `plan` has:

- `bounds`, for `span_metrics`;
- `aggregate`, a list of `(name, drop, how)`;
- `log_window`, in seconds;
- `drop_logs`, a function that says `True` for the events to delete, but **an error is never deleted**;
- `keep_trace`, a function from the list of a trace's spans to `True` or `False`.

It returns `{"telemetry": ..., "before": ..., "after": ...}`: the new telemetry and the two bills. The series in the
result are the aggregated input series, followed by the span metrics. Those count **every** span that came in, sampled
or not, so that the dashboards do not notice. The spans that are left keep their order. Logs are first deleted, then
collapsed.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.

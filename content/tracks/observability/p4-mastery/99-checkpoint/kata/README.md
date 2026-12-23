# The Investigation

Write `investigate.py`. The evidence is a dict:

- `points`: one per minute, in order: `{"minute": 602, "good": 980, "total": 1000}`;
- `bad` and `good`: two lists of traces. A trace is a list of spans: `{"id", "parent", "service", "name", "start",
  "end"}`, where `parent` is the `id` of another span, or `None`;
- `changes`: a list of `{"minute", "what"}`;
- `month_total`: the requests expected in the whole month.

An `objective` is a share, such as `0.999`.

## Since when: `onset(points, objective, factor=14.4, need=3)`

The first minute of the first run of at least `need` minutes with a **burn rate above** `factor`. The burn rate of a minute is
its error ratio divided by `1 - objective`. A minute with no requests says nothing: it does not count towards the run, and
does not end it. Returns `None` if there is no such run.

## How bad: `budget_spent(points, objective, month_total)`

All the failures in `points`, as a share of the failures that the month allows.

## Where: `self_times(trace)` and `culprit(bad, good)`

`self_times` gives, for each `(service, name)`, the seconds spent in those spans **themselves**: the span's duration minus the
time in which at least one of its direct children was running. Children may overlap, and may start before or end after their
parent because of clock skew or asynchronous work: only what lies inside the parent counts. Spans with the same service and
name add up. A span whose parent is not in the trace is treated like a root.

`culprit` returns `(service, name, extra)` for the operation whose **mean self time per trace** grew most from the good traces
to the bad ones, where `extra` is the difference in seconds. An operation that is missing from a trace counts as 0 there. On a
tie, take the first in alphabetical order. With no bad traces or no good ones, or if nothing grew, return `None`.

## What changed: `suspects(changes, start, window=30)`

The changes made from `window` minutes before `start` up to `start` itself, both included, the **closest to the start first**. For
the same minute, keep the order given. A change after the start is no suspect.

## `investigate(evidence, objective)`

A dict with `start`, `minutes`, `budget_spent`, `culprit`, `suspects` (the `what` of each) and `summary`. If there is no onset, it
returns `None`.

- `minutes` counts, from the start on, the minutes whose burn rate is above 14.4.
- `budget_spent` uses only the points **from the start on**.
- `summary` is a text of up to four lines, for the incident channel. Minutes are minutes of the day, written `HH:MM`:

```text
Started at 10:02 and lasted 14 bad minutes.
It spent 38% of the month's error budget.
Slowest part: acme POST /charge, +4.80 s per request.
Changed just before: enable retries; deploy shop 41.
```

The percentage has no decimals. Leave out the third line if there is no culprit, and the fourth if there are no suspects.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.

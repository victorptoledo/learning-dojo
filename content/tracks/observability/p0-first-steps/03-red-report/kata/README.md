# RED Report

A service writes one JSON object per request:

```json
{"route": "/pay", "status": 200, "duration_ms": 48.5}
```

Write `report.py`, four functions that turn those lines into a report.

| Function | Does |
| --- | --- |
| `parse(lines)` | returns `(events, skipped)`. Blank lines are ignored. A line that is not valid JSON, is not an object, or lacks `route`, `status` or `duration_ms` is not an event: count it in `skipped` and go on |
| `percentile(values, p)` | the nearest-rank percentile: sort, take position `ceil(p / 100 * n)` counting from 1 (at least 1). An empty list, or a `p` outside 0 to 100, raises `ValueError`. Do not change the list you were given |
| `red(events, window_seconds)` | a dict from route to `{"rate", "error_ratio", "mean_ms", "p50_ms", "p99_ms"}`. `rate` is requests per second. An error is a status of 500 or more: a 404 is not the service's failure |
| `worst(report, slow_ms)` | the routes users suffer on, as a list: those with an `error_ratio` above 0.01 or a `p99_ms` above `slow_ms`. Highest error ratio first, then highest p99, then the route name |

Nothing is rounded. Run the visible tests with `uv run pytest`; hidden tests and ruff run when you
save.

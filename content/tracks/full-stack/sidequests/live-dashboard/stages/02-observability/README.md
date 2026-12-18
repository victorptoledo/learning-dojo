Add the three signals.

**Trace context** (W3C): `parseTraceparent(header)` reads `version-traceid-parentid-flags`
(2, 32, 16 and 2 lowercase hex digits, surrounding spaces allowed) into `{ traceId, parentId,
sampled }` (sampled is bit 1 of the flags), or returns `null` for anything else, an all-zero id
or version `ff`. `childTraceparent(parent, spanId, newTraceId)` is the header for a call you
make: version `00`, the parent's trace id (or `newTraceId` without one), your span id, and the
parent's sampled flag (`01` without one).

**Logs**: `createLogger(write, now, minLevel = "info", context = {})` returns a `Logger`.
`log(level, msg, fields)` writes one JSON line `{ time, level, msg, ...context, ...fields }`
(levels below `minLevel` are dropped; order debug, info, warn, error); a key matching
`password`, `token`, `secret`, `authorization` or `cookie` (any case) has its value replaced by
`[redacted]`. `child(fields)` returns a logger with more context, such as the trace id.

**Metrics**: `Histogram(buckets)` with increasing upper bounds (`Error` otherwise), `observe`,
`count`, `sum` and `counts` (cumulative: values ≤ each bound). `quantile(q)` estimates like
Prometheus: rank `q × count`; in the first bucket whose count reaches it, interpolate linearly
from the previous bound (0 for the first) to this one; past the last bound, the last bound;
`NaN` when empty. `RedMetrics(buckets)`: `record(route, status, ms)` and `snapshot()`: per route
(sorted) `{ requests, errors (status ≥ 500), errorRatio, p95 }` with p95 rounded to 0.1.

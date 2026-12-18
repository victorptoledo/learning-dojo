Every model call leaves a record: a dict with `route`, `status` (`ok`, `refused`, `429`, `5xx` or
`timeout`), `latency_ms`, `tenant` and `cost`, and optionally `cached`, `fallback` and `feedback`
(1 or -1 when the user rated it).

| Function | Returns |
| --- | --- |
| `percentile(values, p)` | the nearest-rank percentile (the value at rank `ceil(p/100 × n)`, at least 1, in sorted order); `None` for no values |
| `summarize(records)` | for each route, sorted by name: `requests`, `error_rate` (429, 5xx, timeout), `refusal_rate`, `p50_ms`, `p95_ms`, `fallback_rate`, `cache_hit_rate` (rates to 3 decimals), `cost` (6 decimals) and `thumbs_down_rate` (among rated calls, 3 decimals; `None` if none were rated) |
| `tenant_costs(records)` | cost per tenant, sorted by tenant |
| `alerts(current, baseline)` | messages, in this order for each route, then tenants |

Only routes with at least `MIN_SAMPLE` (20) requests now can alert:

- `answer: error rate 10.0% > 5.0%` when errors pass 5%;
- `answer: p95 latency 2000 ms > 1.5 x 1037 ms` when p95 passes 1.5 times the baseline's;
- `answer: thumbs down 25.0%, was 10.0%` when it rose by 10 points or more.

And `tenant tiny: cost 0.50 > 10 x 0.04` for a tenant now spending more than ten times its
baseline.

> [!NOTE]
> Alert on symptoms users feel and on cost anomalies, not on every cause: a 429 storm that
> retries absorb is a graph, an error rate users see is a page.

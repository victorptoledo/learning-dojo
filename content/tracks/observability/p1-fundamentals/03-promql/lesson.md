# PromQL: Rates, Aggregation and Recording Rules

PromQL looks odd for a day and obvious afterwards. Almost every query you write at work has the
same shape: **select** series, take a **rate**, **aggregate**, and maybe **divide**.

## Selecting

```promql
http_requests_total{job="shop", code=~"5..", route!="/healthz"}
```

The matchers are `=`, `!=`, `=~` (regular expression) and `!~`. Expressions are anchored, so
`code=~"5"` does not match `500`.

This is an **instant vector**: for each series, its most recent sample, provided it is less than five
minutes old. Add a duration and you get a **range vector**, all the samples in that window:

```promql
http_requests_total{job="shop"}[5m]
```

A range vector cannot be drawn. It is the input of functions such as `rate()`.

## Counters go through `rate`

The value of a counter is meaningless: it depends on when the process started. What you want is
how fast it grows.

| Function | Gives |
| --- | --- |
| `rate(c[5m])` | average increase per second over 5 minutes |
| `increase(c[1h])` | total increase over the window, that is, rate times its length |
| `irate(c[5m])` | rate between the last two samples: jumpy, for zoomed-in graphs only |

`rate` understands **resets**. When a process restarts and the counter falls from 900 to 0, it adds
what came after instead of showing a negative number. Three rules follow:

1. **Rate first, sum later.** `sum(rate(x[5m]))` is right. If you sum first, the reset of one
   instance looks like a small dip of the total, and the maths breaks.
2. **The window holds at least four scrapes.** With a 30 s interval, use `[2m]` or more. With only
   one sample inside, `rate` returns nothing.
3. **`increase` may give fractions.** It extrapolates to the edges of the window, so 3 events may
   show as 3.2.

Never use `rate` on a gauge. For gauges there are `delta()`, `deriv()` and `avg_over_time()`.

## Aggregating

```promql
sum by (route) (rate(http_requests_total{job="shop"}[5m]))
sum without (instance) (rate(http_requests_total{job="shop"}[5m]))
```

`by` keeps only the labels you list; `without` drops them and keeps the rest. In a shared rule
prefer `without (instance)`, because a label added next year survives it. The operators are `sum`,
`avg`, `min`, `max`, `count`, `topk`, `quantile` and a few more.

## Dividing: vector matching

A binary operator pairs series whose labels are **identical** on both sides. Series without a
partner disappear, silently.

```promql
  sum by (route) (rate(http_requests_total{code=~"5.."}[5m]))
/
  sum by (route) (rate(http_requests_total[5m]))
```

Both sides have only `route`, so they match. There is still a trap: a route that never failed has no
5xx series, therefore no numerator, therefore **no result**, where you wanted 0. Give it a zero:

```promql
(
    sum by (route) (rate(http_requests_total{code=~"5.."}[5m]))
  or
    sum by (route) (rate(http_requests_total[5m])) * 0
)
/
  sum by (route) (rate(http_requests_total[5m]))
```

`a or b` returns all of `a`, plus the series of `b` with no match in `a`.

When one side has more labels, say which side is "many":

```promql
# add the version of each instance, taken from an info metric whose value is always 1
rate(http_requests_total[5m])
  * on (job, instance) group_left (version)
app_build_info
```

## When something is missing

- `up == 0` lists the targets Prometheus knows but cannot scrape.
- `absent(up{job="shop"})` returns 1 when no series matches at all. That happens when the whole job
  is gone from service discovery, and then `up == 0` returns nothing.
- A comparison **filters**: `queue_messages > 100` returns the series above 100. Write `> bool 100`
  to get 0 or 1.

## Recording rules

A query that is slow, or used in five places, becomes a **recording rule**: Prometheus evaluates
it on a schedule and stores the result as a new series.

```yaml
groups:
  - name: shop-red
    interval: 30s
    rules:
      - record: job_route:http_requests:rate5m
        expr: sum by (job, route) (rate(http_requests_total[5m]))
```

The convention is `level:metric:operations`: the labels that are left, the metric, what was done.
Keep numerators and denominators as separate rules too. Ratios cannot be aggregated later, but
sums can.

`promtool check rules` finds syntax mistakes, and `promtool test rules` runs unit tests: you
write input series and the values you expect. You use both in the next kata.

## Summary

- Select, rate, aggregate, divide. Rate comes before sum, always.
- The range must cover at least four scrapes, and gauges never go through `rate`.
- Matching drops series with no partner. Fill in zeros with `or ... * 0`.
- `absent` finds what is not there; recording rules store what is asked often.

## Further reading

- Prometheus, "Querying basics": <https://prometheus.io/docs/prometheus/latest/querying/basics/>
- Prometheus, "Operators" and vector matching: <https://prometheus.io/docs/prometheus/latest/querying/operators/>
- Prometheus, "Recording rules": <https://prometheus.io/docs/practices/rules/>
- Prometheus, "Unit testing for rules": <https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/>
- *Prometheus: Up & Running*, Julien Pivotto and Brian Brazil (O'Reilly, 2nd edition, 2023)

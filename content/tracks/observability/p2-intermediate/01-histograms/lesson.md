# Histograms and Percentiles: Classic and Native

A percentile needs the distribution, and a histogram is the cheapest distribution you can afford:
it drops each observation into a bucket and keeps the counts. The price is precision. This lesson is
about knowing how much of it you gave up.

## The query

```promql
histogram_quantile(0.99,
  sum by (le, route) (rate(http_request_duration_seconds_bucket{job="shop"}[5m])))
```

Read it inside out. Take the rate of every bucket, add up the instances **while keeping `le`**, and
ask for the quantile. If you forget `le` in the `by`, the result is empty. Buckets are counters, so
they add up across instances, and that is why you can get the p99 of a whole service this way,
which is impossible from the p99 of each instance.

## The guess inside a bucket

Suppose 100 requests fell like this:

| `le` | cumulative | in this bucket |
| --- | --- | --- |
| 0.1 | 60 | 60 |
| 0.5 | 90 | 30 |
| 1 | 100 | 10 |

The p95 is the 95th observation. It lies in the bucket from 0.5 to 1, halfway through its 10
observations. Prometheus assumes they are **spread evenly** and answers `0.5 + 0.5 × 5/10 = 0.75`.

In reality all ten could have taken 0.51 s. The answer is only as good as the bucket is narrow.
Three consequences:

- A percentile that never moves from a strange value is often the bucket's shape and not your
  service.
- If the quantile falls in the `+Inf` bucket, the result is the **highest finite bound**. A p99
  stuck at exactly 10 s with a top bucket of 10 means "at least 10".
- The same data with different buckets gives different percentiles, so compare only like with like.

## Choosing buckets

Choose bounds for the **decisions** you will make. If your objective says "under 300 ms", then 0.3
must be a bound. With it, the share of fast requests is exact, with no guessing:

```promql
  sum(rate(http_request_duration_seconds_bucket{job="shop", le="0.3"}[5m]))
/
  sum(rate(http_request_duration_seconds_count{job="shop"}[5m]))
```

This **threshold ratio** has everything a percentile lacks: it is exact, it can be added up, and it
works as an SLI. Use percentiles to look and threshold ratios to decide.

Put more bounds around the objective and fewer far from it. Ten or so is normal. Remember that
each bound is another series for every label combination: 12 buckets × 40 routes × 30 instances is
14,400 series before `sum` and `count`.

> [!NOTE]
> Prometheus 3 normalises `le` values, so the bound of one second is `le="1.0"`. The text format may
> say `le="1"`, but after the scrape you must query `le="1.0"`. A regular expression such as
> `le=~"1(\\.0)?"` works in both places.

## Native histograms

A **native histogram** stores the whole distribution in **one series**. Its buckets are exponential:
each bound is the previous one multiplied by a fixed factor, and only buckets with data take space.
You do not choose bounds, only a resolution.

| | Classic | Native |
| --- | --- | --- |
| Series per label set | one per bucket, plus 2 | one |
| Bounds | you choose, before the data | exponential, chosen by a growth factor |
| Relative error | depends on your bounds | small and known, a few percent |
| Query | `rate(x_bucket[5m])`, keep `le` | `rate(x[5m])`, no `le` |
| Exact share under 0.3 s | yes, if 0.3 is a bound | interpolated by `histogram_fraction` |

```promql
histogram_quantile(0.99, sum by (route) (rate(http_request_duration_seconds[5m])))
histogram_fraction(0, 0.3, sum(rate(http_request_duration_seconds[5m])))
```

They have been stable since Prometheus 3.9. Scraping them is off by default and is turned on with
`scrape_native_histograms: true`. OpenTelemetry's **exponential histograms** become native
histograms when they arrive. To migrate, scrape both for a while
(`always_scrape_classic_histograms: true`), move the dashboards and alerts, and then drop the
classic ones.

There is also a middle way: **native histograms with custom buckets** keep the bounds you chose, in
the compact storage.

## Histogram or summary

A summary computes its percentiles in the process, over that process's observations. They are
precise, and cannot be combined across instances. Choose a summary only when there is one
instance, or when you need only its `_sum` and `_count`.

## Exemplars

An **exemplar** is one sample observation attached to a bucket, with its trace ID. On a dashboard
it shows up as a dot over the graph: click the dot at 4 seconds and you are in the trace of a request
that took 4 seconds. It is the bridge from "the p99 is bad" to "here is one of them".

## Summary

- `histogram_quantile` needs `le` kept, and guesses evenly inside the bucket.
- Put a bound on each objective; the ratio under it is exact and can be aggregated.
- Native histograms use one series, need no bounds and have a small known error.
- Exemplars connect a bucket to a trace.

## Further reading

- Prometheus, "Histograms and summaries": <https://prometheus.io/docs/practices/histograms/>
- Prometheus, "Native histograms" specification: <https://prometheus.io/docs/specs/native_histograms/>
- Prometheus, `histogram_quantile` and `histogram_fraction`: <https://prometheus.io/docs/prometheus/latest/querying/functions/>
- OpenTelemetry, "Exponential histogram": <https://opentelemetry.io/docs/specs/otel/metrics/data-model/#exponentialhistogram>

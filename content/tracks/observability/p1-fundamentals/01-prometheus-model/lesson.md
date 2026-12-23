# The Prometheus Model: Series, Types and Good Metrics

**Prometheus** is a time series database with a scraper, a query language and an alert evaluator
in one binary. Its data model is small, and everything later in this track stands on it.

## A time series

A **series** is a metric name plus a set of labels, and a list of timestamped numbers:

```text
http_requests_total{job="shop", instance="10.0.0.7:8080", route="/pay", code="200"}
    10:00:00 → 41207    10:00:15 → 41266    10:00:30 → 41330
```

Change any label value and you have a **different series**, with its own storage and memory. The name
itself is only a label called `__name__`.

## Pull, targets and `up`

Applications do not send metrics to Prometheus. Each one exposes them over HTTP, usually at
`/metrics`, and Prometheus **scrapes** every target on a fixed interval such as 15 or 30 seconds.
Targets come from service discovery (Kubernetes, EC2, files). Prometheus adds two labels to what it
reads: `job` (the kind of thing) and `instance` (which one).

For every scrape it also writes a series of its own: `up`, 1 when the scrape worked and 0 when it
did not. A service that vanished cannot report that it is down, but `up` can.

Two cases do not fit pulling. A batch job may end before anyone scrapes it, so it leaves its
result in the **Pushgateway**. Software you cannot change gets an **exporter** next to it, a small
process that translates its numbers (`node_exporter`, `postgres_exporter`).

## The text format

This is what a scrape returns:

```text
# HELP http_requests_total Requests handled, by route and status code.
# TYPE http_requests_total counter
http_requests_total{code="200",route="/pay"} 41330
http_requests_total{code="500",route="/pay"} 12
# HELP queue_messages Messages waiting in the queue.
# TYPE queue_messages gauge
queue_messages 7
```

There are no timestamps: the scrape gives the time. In label values, a backslash, a double quote
and a line feed are written `\\`, `\"` and `\n`.

## Types

| Type | Behaviour | Use for | Read it with |
| --- | --- | --- | --- |
| **counter** | only goes up, back to 0 on restart | requests, errors, bytes sent | `rate()`, `increase()` |
| **gauge** | goes up and down | queue length, temperature, memory in use | the value, `max_over_time()` |
| **histogram** | counts observations per bucket, plus a sum and a count | durations, sizes | `histogram_quantile()` |
| **summary** | percentiles computed inside the process | rarely: they cannot be combined | the value |

If in doubt between a counter and a gauge, ask what a missed scrape costs. A gauge of "requests in
the last minute" loses whatever happened between two scrapes. A counter loses nothing, because the
next scrape includes it.

A **classic histogram** is a family of counters. Each `_bucket` has a label `le` ("less than or
equal") and is **cumulative**, so `le="0.5"` also counts everything under 0.1:

```text
http_request_duration_seconds_bucket{le="0.1"} 900
http_request_duration_seconds_bucket{le="0.5"} 980
http_request_duration_seconds_bucket{le="+Inf"} 1000
http_request_duration_seconds_sum 71.4
http_request_duration_seconds_count 1000
```

**Native histograms** keep all of that in one series with many fine buckets. They have been stable
since Prometheus 3.9, and phase 2 compares both.

## Naming

- Use **base units** and say them in the name: `_seconds`, `_bytes`, `_ratio`. Not milliseconds,
  not percent.
- Counters end in `_total`: `payments_failed_total`.
- One metric is one thing. `sum()` over all its labels should mean something.
- Do not put a label's value in the name: `http_requests_total{code="500"}`, not
  `http_500_requests_total`.

OpenTelemetry names metrics with dots (`http.server.request.duration`, unit `s`). When they reach
Prometheus they usually become `http_server_request_duration_seconds`.

## Cardinality

The **cardinality** of a metric is how many series it has: the product of the values its labels can
take. Multiply before you add a label:

```text
5 methods × 40 routes × 8 codes × 30 instances                =      48,000 series
the same with 10,000 user ids                                 = 480,000,000 series
```

A histogram multiplies that again by its buckets. Every active series costs memory, and an
unbounded label is the most common way to kill a Prometheus server. The usual suspects:

- user, order, session and request ids;
- raw URLs, because `/orders/81` and `/orders/82` are two values. Use the template `/orders/{id}`;
- error messages, which contain ids and timestamps;
- anything a client can choose freely, such as a header.

Those belong in logs and traces. As a safety net, `sample_limit` makes Prometheus reject a whole
scrape that returns too many samples, and many client libraries can cap a metric and count the
rest in an overflow series.

## Initialise what you expect

A series does not exist until it is first used. A counter of failures that never failed is absent,
not zero, and a query on it returns nothing. Create the label combinations you know in advance
with the value 0, so that "no failures" and "no data" look different.

## Summary

- A series is a name and labels; each label value multiplies the number of series.
- Prometheus pulls from targets, adds `job` and `instance`, and records `up`.
- Count with counters, show levels with gauges, time things with histograms.
- Base units in the name, `_total` for counters, templates and never ids in labels.

## Further reading

- Prometheus, "Data model": <https://prometheus.io/docs/concepts/data_model/>
- Prometheus, "Metric and label naming": <https://prometheus.io/docs/practices/naming/>
- Prometheus, "Instrumentation": <https://prometheus.io/docs/practices/instrumentation/>
- Prometheus, "Exposition formats": <https://prometheus.io/docs/instrumenting/exposition_formats/>

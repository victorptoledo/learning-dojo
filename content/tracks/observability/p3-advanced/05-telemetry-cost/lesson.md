# Telemetry Cost: Paying for Answers, Not for Bytes

Telemetry grows by itself. Each incident adds a few logs, each team a few labels, and nobody removes
anything, until the bill is as large as that of the system it watches. Cutting at random makes you blind.
This lesson is about cutting on purpose.

## What drives the bill

| Signal | You pay for | Grows with |
| --- | --- | --- |
| Metrics | active series, samples stored | labels × instances × buckets |
| Logs | bytes ingested, indexed and kept | requests × lines × size |
| Traces | spans ingested and kept | requests × spans per request |

Traffic doubles your logs and traces and leaves metrics alone. New instances and new labels do the
opposite. When a bill jumps, ask first which of these moved.

## Metrics: find the big ones

Prometheus can tell you about itself:

```promql
topk(10, count by (__name__) ({__name__=~".+"}))            # series per metric
count(count by (route) (http_requests_total))              # values of one label
sum(scrape_samples_post_metric_relabeling) by (job)        # samples per job
```

The first query is heavy on a large server; the page *Status → TSDB status* shows the same for free, with
the labels that have most values. `promtool tsdb analyze` does it offline. Then compare with what is
**used**: metrics that no dashboard, rule or alert mentions. In most companies that is more than half of
them. `mimirtool` and vendor pages can produce that list.

Ways to cut, from the best to the bluntest:

1. **Fix it at the source.** Remove the label or use a template. Nothing is created.
2. **Aggregate before storing,** with recording rules or in the Collector, and keep the detail for a short time.
3. **Drop at scrape time:**

```yaml
metric_relabel_configs:
  - source_labels: [__name__]
    regex: go_gc_.*|http_request_size_bytes_bucket
    action: drop
```

> [!WARNING]
> `labeldrop` looks tempting: drop `user_id` and the series merge. They do not. Two series that become
> identical in one scrape are **duplicates**, and Prometheus rejects or loses samples. Dropping a label is only
> safe if what is left is still unique. To merge, you need a real aggregation (`sum`).

4. **Native histograms** in place of a dozen classic buckets.
5. **Longer intervals.** From 15 s to 60 s is a quarter of the samples, and the same number of series. It
   also slows down every alert.

Set limits so that an accident stays small: `sample_limit` and `label_limit` per scrape, and an alert on
the growth of `prometheus_tsdb_head_series`.

## Logs: volume, index and retention

Two families of stores behave very differently:

| | Full-text index (Elasticsearch, OpenSearch) | Label index (Grafana Loki) |
| --- | --- | --- |
| Indexes | the content of every field | a few labels per stream |
| Ingest and storage | expensive | cheap, compressed in object storage |
| Searching any word over a month | fast | slow: it reads the chunks |
| Goes wrong when | mappings explode with new fields | labels have high cardinality |

Columnar stores such as ClickHouse are a third option: no full index, fast scans, and good at grouping wide
events by any field.

In Loki, a **stream** is a set of labels, like a series in Prometheus. Use `service`, `environment`,
`cluster`. Never `trace_id` or `user_id` as a label: put them in the line or in **structured metadata**, which
can be searched without making streams. (Its old agent, Promtail, reached its end of life in March 2026. New
set-ups use Grafana Alloy or the OpenTelemetry Collector.)

What to do with volume, in order:

1. **Delete** what nobody reads: health checks, debug in production, "started" and "finished".
2. **Merge** ten narrow lines into one wide event.
3. **Collapse** repeats: one line with `count: 4812` in place of 4,812 lines.
4. **Turn counts into metrics:** a line that is only ever counted should be a counter.
5. **Sample** the successes, keep the failures.
6. **Retention by class:** debug for 3 days, application for 30, audit for years in cheap storage.

## Traces

Sampling does most of the work. The rest is the number of spans: remove the instrumentation that makes a span
per function or per cache read, and long attributes such as whole SQL statements with their values.

## Show the cost to those who create it

A central team cannot review each label of forty services. What works:

- a **budget** per team, in series and in gigabytes per day, with a chart that everyone can see;
- a check in review: "what question does this answer, and how many series is it?";
- a yearly question for every dataset: when was it last queried?

And look at the other side of the scale. An hour of outage has a price. If a trace that costs 200 a month
shortens the next incident by 40 minutes, it is cheap. The aim is not the smallest bill; it is a bill in
which each line has an answer behind it.

## Summary

- Metrics cost by series, logs by bytes, traces by spans.
- Find the largest, compare with what is used, and cut at the source first.
- Dropping a label does not aggregate; it creates duplicates.
- Choose the store by the questions, keep identifiers out of Loki labels, and set retention by class.
- Give teams budgets and visibility.

## Further reading

- Prometheus, "Storage" and sizing: <https://prometheus.io/docs/prometheus/latest/storage/>
- Prometheus, `metric_relabel_configs`: <https://prometheus.io/docs/prometheus/latest/configuration/configuration/#metric_relabel_configs>
- Grafana Loki, "Label best practices": <https://grafana.com/docs/loki/latest/get-started/labels/bp-labels/>
- Grafana, "Promtail" end of life: <https://grafana.com/docs/loki/latest/send-data/promtail/>

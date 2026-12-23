# Watching a Worker

The `orders` worker takes orders from a queue. Its metrics, scraped every 30 seconds:

- `orders_processed_total{job, instance, result}`, a counter, with `result` equal to `ok` or `failed`;
- `order_duration_seconds`, a classic histogram;
- `orders_oldest_message_age_seconds{job, instance}`, a gauge: how long the oldest waiting order has waited.

## `orders.rules.yml`

**Recording rules** (group `orders-recordings`), for `job="orders"`, keeping only the label `job`:

| Record | Value |
| --- | --- |
| `job:orders_processed:rate5m` | orders per second |
| `job:orders_failed_per_processed:ratio_rate5m` | share that failed: 0 if none did, and no sample if nothing was processed |
| `job:order_duration_seconds:p95_5m` | the 95th percentile of the duration |

**Alerts** (group `orders-alerts`), all with `severity: page` and `team: orders`:

| Alert | Fires when | Holds | `summary` |
| --- | --- | --- | --- |
| `OrdersFailing` | more than 5% fail | 5m, and keeps firing for 5m | the share as a percentage, then ` of orders are failing`: `12.5% of orders are failing` |
| `OrdersStuck` | the oldest order has waited more than 600 s | 2m | `the oldest order has waited more than 10 minutes` |
| `OrdersMetricsMissing` | `orders_processed_total` of this job does not exist | 10m | `no metrics from the orders worker` |

Their `runbook_url` is `https://runbooks.example.com/` followed by `orders-failing`, `orders-stuck` and
`orders-missing`. The labels of the alerts are `job`, `severity` and `team`, and nothing else.

## `dashboards/orders.json`

Fix the Grafana dashboard so that it answers "are orders going through?":

- Four panels: the **stat** panels for the failed share and the age of the oldest order in the top row
  (`y` is 0), and **timeseries** panels for orders per second and the p95 below them. They must not
  overlap, and must fit in the grid's 24 columns.
- The failed share, the rate and the p95 are read from your recording rules, and the age from its
  gauge.
- Units: `percentunit` for the share, `s` for times, `ops` for the rate.
- Both stat panels have a red threshold step at the value where their alert fires.
- Titles are for people: no underscores, and more than one word.
- An annotation named `Deploys`, with any expression that marks a change of `app_build_timestamp_seconds`.
- Keep the `uid` and the `datasource` variable. Every panel uses `${datasource}`.

The dojo runs `promtool` on the rules, with hidden unit tests, and checks the JSON with `jq`.

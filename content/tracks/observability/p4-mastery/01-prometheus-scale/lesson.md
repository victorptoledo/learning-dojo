# Prometheus at Scale: Two Servers, Many Clusters, Years of Data

One Prometheus server on a good machine handles millions of active series. Many companies never need
more. The rest of this lesson is for the day you do, and to help you notice when you do not.

## What one server is

Prometheus is deliberately a **single node** with a local disk. New samples go to memory (the *head*)
and to a write-ahead log. Every two hours the head becomes a compressed **block** on disk, and blocks are
merged and finally deleted by retention.

Rules of thumb:

- **Memory** follows active series: a few kilobytes each, more with long labels, plus queries.
- **Disk** follows samples: `series / interval × retention × 1 to 2 bytes`.

```text
2,000,000 series every 30 s for 15 days at 1.5 bytes:
2,000,000 / 30 × 1,296,000 s × 1.5  ≈ 130 GB
```

- **Churn** counts too. With each deployment new pods bring new series, while the old ones remain in the
  head for hours. Many small deployments can cost more than many pods.

A restart replays the log, which can take minutes, and the data is lost with the disk. So one server is
neither highly available nor an archive.

## Availability: a pair

Run **two identical servers** that scrape the same targets. They do not talk to each other. Both evaluate
the same alerts and send them to every Alertmanager of a **cluster**, which removes the duplicates. Give each a
different external label (`replica: a`, `replica: b`).

Their samples are taken at slightly different moments, so graphs differ a little. Something above has
to choose between them: a load balancer that sticks to one, or a query layer that removes duplicates.

> [!IMPORTANT]
> Alerting should depend on as little as possible. Evaluate the critical alerts in the Prometheus next to
> the service, not in a central store on the other side of a network that may be what is broken.

## Growing

| Approach | How | Fits |
| --- | --- | --- |
| **Split by function** | one server per team or cluster | almost always the first step |
| **Shard** | `hashmod` on the target's address divides the scrapes among N servers | one job too large for a server |
| **Federation** | a global server scrapes `/federate` of others | a **few aggregated** series, never everything |
| **Remote write** | each server streams samples to a central store | a global view and long retention |

In **agent mode** (`--agent`) Prometheus only scrapes and forwards: no local queries, no rules. It is right for
small remote clusters. Remote write keeps a queue in the write-ahead log, so a central outage of up to about
two hours is recovered later.

## Long-term stores

- **Thanos** puts a sidecar next to each Prometheus. It uploads blocks to object storage, and a query layer
  joins all of them. Least change to what you have.
- **Grafana Mimir** (from Cortex) receives remote write, shards and replicates by series, and has tenants and
  limits. More parts to run, and it scales further.
- **VictoriaMetrics** and managed services accept the same protocol and PromQL, or something close to it.

They all answer PromQL, so dashboards do not change. What changes is who operates it. A managed service is
often cheaper than half an engineer.

Do you need two years of data at 30 s? Capacity planning needs hourly numbers. Keep recording rules for long,
and raw data for weeks. Thanos can also **downsample** to 5 minutes and 1 hour. That makes long ranges
faster, but it does not save much disk by itself: the raw data is still there until its own retention ends.

## On Kubernetes

Targets come and go by the minute, so discovery comes from the Kubernetes API. With the **Prometheus
Operator**, teams declare what to scrape:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: shop
spec:
  selector:
    matchLabels: { app: shop }
  endpoints:
    - port: http-metrics
      interval: 30s
```

Four sources, often confused:

| Source | Tells you |
| --- | --- |
| your application | RED for your users |
| **cAdvisor**, in the kubelet | CPU and memory used by containers |
| **kube-state-metrics** | what Kubernetes thinks: desired and ready replicas, restarts, reasons |
| **node_exporter** | the machine: disks, network, pressure |

Two good questions join them: `kube_deployment_status_replicas_available` below the desired number, and
`rate(container_cpu_cfs_throttled_periods_total[5m])` for a service that is slow with a low CPU use. These
sources are also where series explode, so drop what you do not use at scrape time.

## Limits are kindness

In a shared system someone will add a bad label on a Friday. Set `sample_limit` per scrape, a limit on series
per tenant, `query.max-samples` and `query.timeout`. A rejected team opens a ticket; a server that ran out of
memory takes everybody's alerts with it.

## Summary

- One server goes far: size memory by series and disk by samples, and watch churn.
- Two identical servers for availability, with the duplicates removed in Alertmanager.
- Split by function first; federation only for aggregates; remote write for a global view.
- Keep critical alerts local, aggregates for long, raw data for weeks, and set limits.

## Further reading

- Prometheus, "Storage": <https://prometheus.io/docs/prometheus/latest/storage/>
- Prometheus, "Federation": <https://prometheus.io/docs/prometheus/latest/federation/>
- Prometheus, "Remote write tuning": <https://prometheus.io/docs/practices/remote_write/>
- Thanos: <https://thanos.io/tip/thanos/quick-tutorial.md/> and Grafana Mimir: <https://grafana.com/docs/mimir/latest/>
- Prometheus Operator: <https://prometheus-operator.dev/docs/getting-started/introduction/>

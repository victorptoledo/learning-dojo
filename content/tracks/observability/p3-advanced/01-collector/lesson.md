# The OpenTelemetry Collector: Pipelines You Control

Without anything in between, every service knows the address, protocol and password of every
telemetry backend. Changing vendor means redeploying everything, and hiding a leaked field means
fixing twenty repositories. The **Collector** is a process that sits in the middle: services send
OTLP to it, and it decides what happens next.

## Five kinds of parts

```yaml
receivers:                 # how data gets in
  otlp:
    protocols:
      grpc: { endpoint: 0.0.0.0:4317 }
      http: { endpoint: 0.0.0.0:4318 }

processors:                # what happens on the way
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20
  attributes/privacy:
    actions:
      - { key: http.request.header.authorization, action: delete }

exporters:                 # how data gets out
  otlp_http/traces:
    endpoint: https://tempo.internal:4318
    sending_queue:
      batch: {}

extensions:                # services around the pipelines
  health_check: {}

service:                   # what is really switched on
  extensions: [health_check]
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, attributes/privacy]
      exporters: [otlp_http/traces]
```

The fifth kind, **connectors**, joins two pipelines: it is an exporter of one and a receiver of the
other. `span_metrics`, for example, reads spans and produces request counts and durations.

A name is `type` or `type/label`, so that you can have several of one type. Defining a component does
nothing until a pipeline under `service` uses it, and using one you did not define is an error at
start-up. `otelcol validate --config=file.yaml` checks both.

> [!NOTE]
> In 2026 many components were renamed with underscores: `otlphttp` is now `otlp_http`, `spanmetrics` is
> `span_metrics` and `k8sattributes` is `k8s_attributes`. The old names still work, with a warning, and
> most examples on the web use them.

## The order of processors

Data passes through processors **in the order of the list** in the pipeline. The recommended order:

1. **`memory_limiter`** first. It refuses data when memory runs short, before others pile it up.
2. **Drop** what you do not want: filters and sampling. Everything after that costs less.
3. **Enrich from the connection**, such as `k8s_attributes`, which looks at who is calling. If tail
   sampling is in the pipeline, this has to go before it, because the sampler regroups the spans and
   forgets where they came from.
4. **Change** what is left: rename, redact, `transform`.

Then the exporter sends it **in batches**. For years that was the job of the `batch` processor, and
most examples still show it. It was **deprecated in November 2026**: batching now belongs to the
exporter's queue, `sending_queue: { batch: {} }`. The reason is worth knowing. The processor sat
before the queue and answered "received" to the client while the data was only in memory, so a crash
lost it. In the exporter, batching happens after the data is in the queue, and that queue can be on
disk.

## When the backend is down

Each exporter has a queue and retries with growing pauses, for five minutes by default.

| Setting | Effect |
| --- | --- |
| `sending_queue.queue_size` | how much can wait. When it is full, **new data is dropped** |
| `retry_on_failure.max_elapsed_time` | when to give up on a batch. `0` never gives up |
| `sending_queue.storage: file_storage` | the queue lives on disk and survives a restart |

Work out how long an outage you can survive: `queue size / arrival rate`. If you need an hour and
have memory for three minutes, use disk, or put Kafka in the middle.

## Agent and gateway

| | Agent | Gateway |
| --- | --- | --- |
| Runs | next to the app: one per node, or a sidecar | a few replicas behind a load balancer |
| Good for | host metrics, log files, adding pod and node names | redaction, tail sampling, credentials, export |
| Fails | for one node | for everybody, so run several |

The common design uses both: agents collect and add local context, the gateway decides and exports.
Only the gateway holds the vendor's key. Start with one layer, and add the second when you need
something only it can do.

Tail sampling needs **all spans of a trace in the same process**. With several gateways, a first layer
uses the `load_balancing` exporter with the trace ID as routing key, and a second one samples.

## Changing data

The `transform` and `filter` processors use **OTTL**, a small language for telemetry:

```yaml
processors:
  filter/noise:
    error_mode: ignore
    trace_conditions:
      - span.attributes["url.path"] == "/healthz"
  transform/privacy:
    error_mode: ignore
    log_statements:
      - replace_pattern(log.body, "Bearer [^ ]+", "Bearer ***")
```

Dropping one span in the middle of a trace leaves its children without a parent. Drop whole traces, or
spans that have no children.

## Who watches the Collector

It is now on the path of all your evidence. It exports metrics about itself, and three deserve an alert:

- `otelcol_receiver_refused_*`: it is turning data away, usually because of the memory limiter;
- `otelcol_exporter_send_failed_*`: a backend is not taking data;
- `otelcol_exporter_queue_size` close to `otelcol_exporter_queue_capacity`: loss is minutes away.

Deploy it as you deploy a service: pinned version, configuration in Git, validated in CI. Components
have their own stability level, so read it before you depend on one that says *alpha*.

## Summary

- Receivers, processors, exporters, connectors and extensions, switched on under `service`.
- Limit memory first, drop early, enrich, change, and batch in the exporter's queue.
- Know how long your queue lasts, and put it on disk if losing data matters.
- Agents for local context, gateways for decisions and secrets. Monitor the Collector itself.

## Further reading

- OpenTelemetry, "Collector": <https://opentelemetry.io/docs/collector/>
- OpenTelemetry, "Collector configuration": <https://opentelemetry.io/docs/collector/configuration/>
- OpenTelemetry, "Batching migration": <https://opentelemetry.io/blog/2026/collector-batching-migration/>
- Exporter helper: queue, retry and batch: <https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md>
- OTTL: <https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/pkg/ottl>

# Collector Gateway

Complete `otelcol.yaml`, the configuration of an OpenTelemetry Collector gateway. The receiver and the
addresses are given. Keep the names of the exporters.

**Traces**

1. Spans with `url.path` equal to `/healthz` are dropped by a `filter` processor.
2. The `span_metrics` connector counts **all** the remaining spans, before any sampling, with `http.route`
   as an extra dimension.
3. Then `tail_sampling`, waiting `10s` for a trace, keeps: every trace with an error (`status_code`), every
   trace of 2 seconds or more (`latency`), and 5% of the rest (`probabilistic`).
4. What is kept goes to `otlp_http/traces`.

This needs two trace pipelines, because the processors of a pipeline apply to all its exporters. Join them
with the `forward` connector, which passes data on unchanged.

**Logs** go to `otlp_http/logs`. **Metrics**, both those received and those from `span_metrics`, go to
`otlp_http/metrics`.

**Every pipeline that receives from `otlp`** has `memory_limiter` as its first processor, with a
`check_interval` and a limit.

**Privacy.** Traces and logs lose the attributes `http.request.header.authorization` and `user.email`
before export: use an `attributes` processor with the action `delete`.

**Outages**

- All three exporters batch in their `sending_queue`. The `batch` processor is deprecated: do not use it.
- The traces and logs exporters keep their queue on disk, in a `file_storage` extension, and never give up
  on a batch (`max_elapsed_time: 0`).

**Credentials.** The traces and logs exporters send an `authorization` header read from the environment
variables `TRACES_TOKEN` and `LOGS_TOKEN`, written `${env:NAME}`. No secret is in the file.

**Consistency.** Each component you define is used, and each one you use is defined. Extensions, including
`health_check`, are listed under `service`.

The dojo reads the file with `yq` and `jq` and follows the pipelines. To check it with the real program,
run `otelcol-contrib validate --config=otelcol.yaml`.

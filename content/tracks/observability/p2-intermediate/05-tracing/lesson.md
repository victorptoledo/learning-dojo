# Distributed Tracing: Spans, Context and Conventions

One click on "Pay" touches a gateway, a checkout service, a stock service, a queue and a bank. Each has
perfect logs. None of them can say why this click took six seconds. A **trace** can: it is the
story of one request across all of them.

## Spans

A **span** is one timed operation:

| Field | Example |
| --- | --- |
| trace ID (16 bytes), shared by the whole trace | `4bf92f3577b34da6a3ce929d0e0e4736` |
| span ID (8 bytes) and parent span ID | `00f067aa0ba902b7`, parent `53995c3f42cd8ad8` |
| name | `POST /pay` |
| kind | `SERVER`, `CLIENT`, `PRODUCER`, `CONSUMER` or `INTERNAL` |
| start and end | with nanoseconds |
| attributes | `http.response.status_code = 200` |
| events | a retry or an exception, with its time |
| status | unset, ok or error |
| links | to spans of other traces |

The span with no parent is the **root**. Parents and children make a tree, usually drawn as a
waterfall:

```text
gateway   POST /pay            ████████████████████████████████ 6.0 s
checkout    POST /pay           ██████████████████████████████  5.8 s
stock         GET /stock         █ 0.1 s
bank          POST /charge         ███████████████████████████  5.5 s
```

## Reading a waterfall

- **Self time** is a span's duration minus the time covered by its children. A long span full of
  children is only waiting. Look for long **self time**.
- **One after another, or together?** Twenty short database calls in a row are the *N+1* problem.
- **Gaps** between children are time in that service's own code, or an operation nobody
  instrumented.
- **Client against server:** if the caller's span took 900 ms and the callee's 40 ms, the rest went on
  the network, connecting, or waiting in a queue in front of the callee.
- Clocks differ between machines. A child that starts before its parent is clock skew, not time travel.

## Context propagation

The trace holds together because each service tells the next one which trace it is in. The **W3C
Trace Context** standard uses a header:

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             │  └ trace ID, 32 hex digits        └ parent span ID └ flags: 01 = sampled
             └ version
```

Each service **extracts** the context from the request, creates its spans under it, and **injects** a
new header, with its own span ID, in every call it makes. A second header, `tracestate`, carries
values of particular vendors.

A trace breaks in the same few places: a proxy that drops unknown headers, a thread pool that loses
the current context, a hand-written HTTP client, and queues.

**Queues.** Put the context in the message's headers. The consumer can then continue the trace, or
start a new one with a **link** to the producer's span. Use links when a consumer takes a hundred
messages at once, since a span has only one parent, or when messages wait for hours.

**Baggage** is a third header, for values you want in every service, such as a customer tier. It
goes to everyone you call, including third parties, so never put anything private in it.

At the edge, do not trust strangers: a caller could force every request to be sampled. Start a
new trace for requests from outside, and link to theirs if you need it.

## OpenTelemetry

**OpenTelemetry** gives you an API, an SDK for each language, a protocol (**OTLP**, gRPC on port 4317
and HTTP on 4318) and conventions. Two ways to instrument, and you want both:

- **Automatic:** an agent or library covers HTTP, databases and queues with no code.
- **Manual:** you add the spans and attributes that only you know, such as `cart.items`.

```python
with tracer.start_as_current_span("charge card") as span:
    span.set_attribute("payment.provider", provider)
    result = bank.charge(card)
```

Settings come from environment variables such as `OTEL_SERVICE_NAME`, or from a YAML file named in
`OTEL_CONFIG_FILE`. The file format has been stable since March 2026, and several languages support it.

## Conventions

- **Names have low cardinality.** `GET /orders/{id}`, not `GET /orders/8812`. The number goes in an
  attribute.
- **Use the semantic conventions** before inventing: `http.request.method`, `http.route`,
  `http.response.status_code`, `db.system.name`, `server.address`. Tools understand them.
- **Resource attributes** describe who is speaking: `service.name`, `service.version`,
  `deployment.environment.name`. Set `service.name`, or everything is `unknown_service`.
- **Set the status to error** when the operation failed for its caller, and record the exception.
- **Not every function is a span.** Make one where time is spent or a decision is made. A thousand
  spans per request are as unreadable as none.

## Where traces live

Spans go to a backend that stores and searches them: Grafana Tempo, Jaeger (version 2 is built on
the OpenTelemetry Collector), or a vendor. Keeping all of them is expensive, which is why
sampling has a lesson of its own in phase 3.

## Summary

- A trace is a tree of timed spans sharing a trace ID. Look for long self time.
- `traceparent` carries the context: extract, create, inject. Queues need it in message headers.
- Use links for batches, and keep private data out of baggage.
- Low-cardinality names, standard attributes, `service.name` always set.

## Further reading

- OpenTelemetry, "Traces": <https://opentelemetry.io/docs/concepts/signals/traces/>
- W3C, "Trace Context": <https://www.w3.org/TR/trace-context/>
- OpenTelemetry, "Semantic conventions": <https://opentelemetry.io/docs/specs/semconv/>
- Sigelman and others, "Dapper, a Large-Scale Distributed Systems Tracing Infrastructure" (2010): <https://research.google/pubs/dapper-a-large-scale-distributed-systems-tracing-infrastructure/>

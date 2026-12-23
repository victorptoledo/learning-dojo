---
from: go
status: draft
concept: "Follow one request across services"
from_way: "You put a request id in context.Context and log it."
native_way: "otelhttp wraps handlers and clients; tracer.Start(ctx, name) returns a new ctx with the span inside."
sensei_tip: "Always pass on the ctx that Start returned. Using the old one makes siblings where you wanted children, and it still compiles."
---

| Go world | Tracing |
| --- | --- |
| ctx value with an id | span in ctx |
| defer func() { log(time.Since(s)) }() | defer span.End() |
| http.RoundTripper | otelhttp.NewTransport |
| errgroup | children in parallel |

---
from: csharp
status: draft
concept: "Follow one request across services"
from_way: "You pass a CorrelationId through headers and ILogger scopes."
native_way: "System.Diagnostics.Activity is the span; ASP.NET Core and HttpClient already move traceparent."
sensei_tip: "ActivitySource.StartActivity returns null when nobody listens. Use activity?.SetTag, and register the source by name with AddSource."
---

| C# world | Tracing |
| --- | --- |
| Activity | span |
| ActivitySource | tracer |
| Activity.SetTag | attribute |
| Activity.TraceId | trace ID |

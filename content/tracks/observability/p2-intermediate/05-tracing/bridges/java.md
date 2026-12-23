---
from: java
status: draft
concept: "Follow one request across services"
from_way: "You grep a correlation id, set by hand in a filter, in the logs of five services."
native_way: "The OpenTelemetry Java agent creates spans and moves traceparent; you add attributes with Span.current()."
sensei_tip: "Context is thread-local. When you hand work to an executor, wrap it with Context.current().wrap(...), or the trace breaks there."
---

| Java world | Tracing |
| --- | --- |
| X-Correlation-Id filter | traceparent |
| -javaagent | automatic instrumentation |
| @WithSpan | manual span |
| ThreadLocal | current context |

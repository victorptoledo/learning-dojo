---
from: python
status: draft
concept: "Follow one request across services"
from_way: "You pass request_id as an argument, or keep it in a global for the logs."
native_way: "opentelemetry-instrument patches the libraries, and start_as_current_span adds your own spans."
sensei_tip: "asyncio tasks copy contextvars, so the context follows them. A ThreadPoolExecutor does not: run the call inside copy_context()."
---

| Python world | Tracing |
| --- | --- |
| request_id argument | current context |
| with timer(): | with tracer.start_as_current_span() |
| requests hooks | automatic instrumentation |
| raise ... from | span.record_exception |

---
from: java
status: draft
concept: "Ask questions of a running system"
from_way: "You attach a debugger or read a stack trace from the machine that failed."
native_way: "You read telemetry the service already emitted: metrics, logs and traces that carry the same names."
sensei_tip: "A debugger stops one thread on one machine; production problems live between machines. Record what you would have inspected."
---

| Java world | Observability |
| --- | --- |
| debugger, breakpoints | traces and wide events |
| JMX beans | metrics |
| Log4j or Logback files | structured logs with a trace ID |
| Java Flight Recorder | profiles |

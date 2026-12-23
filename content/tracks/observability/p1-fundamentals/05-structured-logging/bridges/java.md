---
from: java
status: draft
concept: "Log events with fields"
from_way: "logger.info(\"Paid \" + amount + \" for \" + orderId) through a pattern layout."
native_way: "SLF4J's fluent API adds key-values, and the encoder writes JSON with the MDC included."
sensei_tip: "MDC lives in the thread. Clear it in a finally block, and with virtual threads or reactive code check that it follows the request."
---

| Java world | Structured logging |
| --- | --- |
| PatternLayout | JSON encoder |
| log.atInfo().addKeyValue(...) | fields |
| MDC.put / MDC.clear | request context |
| catch, log, rethrow | log once, where it is handled |

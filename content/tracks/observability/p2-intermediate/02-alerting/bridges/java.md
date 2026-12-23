---
from: java
status: draft
concept: "Rules and routing for alerts"
from_way: "A catch block sends an e-mail to the team when a payment fails."
native_way: "The service only emits metrics. A rule decides if it matters and Alertmanager decides who hears it."
sensei_tip: "A tree of routes reads like a chain of filters: the first match goes in, and the most specific handler wins."
---

| Java world | Alerting |
| --- | --- |
| mailSender in a catch | alert rule |
| Resilience4j sliding window | rate over a window, with for |
| @ExceptionHandler hierarchy | routing tree |
| log.error dedupe | group_by |

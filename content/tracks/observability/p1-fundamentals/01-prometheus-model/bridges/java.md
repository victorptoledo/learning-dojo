---
from: java
status: draft
concept: "Metrics with labels"
from_way: "A JMX bean per number, with the varying part inside the object name."
native_way: "Micrometer registers Counter, Gauge and Timer with tags, and /actuator/prometheus prints them."
sensei_tip: "Micrometer calls labels tags. The danger is the same: never tag with an id, and check that uri is the template."
---

| Java world | Prometheus |
| --- | --- |
| MBean attribute | series |
| Counter.builder("payments").tag(...) | counter with labels |
| Timer | histogram in seconds |
| AtomicLong shown by a gauge | gauge |

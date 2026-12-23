---
from: java
status: draft
concept: "A pipeline between apps and backends"
from_way: "Logback appenders and a vendor's agent send data from inside the JVM."
native_way: "The app speaks OTLP to a Collector next to it, and the Collector does the rest."
sensei_tip: "It is a chain of servlet filters in front of your telemetry: the order matters, and any filter may stop the data."
---

| Java world | The Collector |
| --- | --- |
| servlet Filter chain | processors, in order |
| AsyncAppender queue | sending_queue |
| discardingThreshold | drop when the queue is full |
| vendor -javaagent | OTLP exporter |

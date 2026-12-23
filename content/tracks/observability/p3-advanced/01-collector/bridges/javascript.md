---
from: javascript
status: draft
concept: "A pipeline between apps and backends"
from_way: "Express middleware and a vendor SDK in each app, each with its key."
native_way: "Apps send OTLP to localhost, and one gateway holds the key and the rules."
sensei_tip: "It is middleware for telemetry. As with app.use, a redaction placed after the exporter protects nothing."
---

| JavaScript world | The Collector |
| --- | --- |
| app.use order | processor order |
| stream.pipe and backpressure | memory_limiter refusing data |
| p-retry | retry_on_failure |
| SDK in each app | one exporter in the gateway |

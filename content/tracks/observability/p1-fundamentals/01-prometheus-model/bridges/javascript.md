---
from: javascript
status: draft
concept: "Metrics with labels"
from_way: "An object used as a map of counts, logged with setInterval."
native_way: "prom-client offers Counter, Gauge and Histogram, with labelNames declared when you create them."
sensei_tip: "In Express, req.path is the raw URL. Use req.route.path, or every order number becomes a series."
---

| JavaScript world | Prometheus |
| --- | --- |
| counts[key]++ | counter.labels(...).inc() |
| setInterval(console.log) | a scrape of /metrics |
| process.memoryUsage() | gauge |
| performance.now() | histogram in seconds |

---
from: go
status: draft
concept: "Metrics with labels"
from_way: "expvar publishes integers and maps as JSON at /debug/vars."
native_way: "client_golang gives CounterVec, GaugeVec and HistogramVec, and promhttp serves /metrics."
sensei_tip: "WithLabelValues takes the values in order, so swapping two of them compiles. With(prometheus.Labels{...}) is safer."
---

| Go world | Prometheus |
| --- | --- |
| expvar.Int | Counter or Gauge |
| expvar.Map | CounterVec |
| /debug/vars | /metrics |
| time.Since(start) | Observe(d.Seconds()) |

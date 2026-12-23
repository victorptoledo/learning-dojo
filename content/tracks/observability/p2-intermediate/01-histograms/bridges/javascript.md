---
from: javascript
status: draft
concept: "Percentiles from histograms"
from_way: "You push durations to an array and sort it to find the 99th."
native_way: "prom-client's Histogram counts into buckets; the percentile is computed in PromQL."
sensei_tip: "performance.now() gives milliseconds and Prometheus wants seconds. Forget to divide and every request is in +Inf."
---

| JavaScript world | Histograms |
| --- | --- |
| array.sort()[n] | histogram_quantile |
| prom-client Summary | cannot be combined |
| prom-client Histogram | can be combined |
| startTimer() | observe on end |

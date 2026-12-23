---
from: python
status: draft
concept: "Percentiles from histograms"
from_way: "numpy.percentile over a list of durations in memory."
native_way: "Histogram.observe(seconds) with bounds you chose, and histogram_quantile at query time."
sensei_tip: "The default buckets of prometheus_client suit web requests. For a job of 20 minutes, everything lands in +Inf."
---

| Python world | Histograms |
| --- | --- |
| numpy.percentile | histogram_quantile |
| numpy.histogram(bins) | buckets |
| a list of floats | counts per bucket |
| Histogram(buckets=...) | bounds at the objective |

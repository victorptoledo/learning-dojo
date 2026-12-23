---
from: java
status: draft
concept: "Percentiles from histograms"
from_way: "You keep all durations in a list, or let Micrometer publish client-side percentiles."
native_way: "You publish histogram buckets and let Prometheus compute percentiles over every instance."
sensei_tip: "In Micrometer, publishPercentiles makes numbers that cannot be combined. Use publishPercentileHistogram or serviceLevelObjectives."
---

| Java world | Histograms |
| --- | --- |
| publishPercentiles(0.99) | summary: cannot be combined |
| publishPercentileHistogram() | buckets |
| serviceLevelObjectives(300ms) | a bound at the objective |
| HdrHistogram | native histogram |

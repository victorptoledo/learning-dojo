---
from: csharp
status: draft
concept: "Percentiles from histograms"
from_way: "You collect Stopwatch values and compute a percentile per server."
native_way: "Histogram<double>.Record, with explicit or exponential buckets chosen in a view."
sensei_tip: "Bounds are configuration in OpenTelemetry .NET: AddView with ExplicitBucketHistogramConfiguration, with no change to the code that records."
---

| C# world | Histograms |
| --- | --- |
| Stopwatch | Record(elapsed.TotalSeconds) |
| AddView(...) | bucket bounds |
| Base2ExponentialBucketHistogram | native histogram |
| percentile per server | percentile of the service |

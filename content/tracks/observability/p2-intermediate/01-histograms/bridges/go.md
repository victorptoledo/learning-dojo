---
from: go
status: draft
concept: "Percentiles from histograms"
from_way: "sort.Slice over a []time.Duration and take an index."
native_way: "HistogramVec with Buckets, or NativeHistogramBucketFactor: 1.1 for a native one."
sensei_tip: "You can set both in the same HistogramOpts. That is the easy way to migrate: expose both and switch the queries later."
---

| Go world | Histograms |
| --- | --- |
| sort and index | histogram_quantile |
| Buckets: []float64{...} | classic |
| NativeHistogramBucketFactor | native |
| ObserveWithExemplar | exemplar |

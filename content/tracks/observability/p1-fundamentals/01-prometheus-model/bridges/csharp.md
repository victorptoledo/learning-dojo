---
from: csharp
status: draft
concept: "Metrics with labels"
from_way: "A PerformanceCounter category installed on each Windows server."
native_way: "A Meter creates Counter<T> and Histogram<T>; the OpenTelemetry exporter shows them to Prometheus."
sensei_tip: "Tags on Add() are labels. An instrument cannot stop you from adding an order id, so the review has to."
---

| C# world | Prometheus |
| --- | --- |
| PerformanceCounter | Meter and instruments |
| counter instance name | labels |
| Counter<long>.Add(1, tags) | counter |
| Histogram<double>.Record(s) | histogram |

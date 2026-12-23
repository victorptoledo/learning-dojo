---
from: csharp
status: draft
concept: "Keep a part of the traces"
from_way: "Adaptive sampling in Application Insights, switched on without anyone noticing."
native_way: "ParentBasedSampler(new TraceIdRatioBasedSampler(0.1)) in code, or the tail sampler in the Collector."
sensei_tip: "If your request counts look too low, check whether a sampler is running and whether itemCount is used."
---

| C# world | Sampling |
| --- | --- |
| adaptive sampling | rate limiting policy |
| itemCount | weight |
| TraceIdRatioBasedSampler | head sampling |
| ActivityTraceFlags.Recorded | the sampled flag |

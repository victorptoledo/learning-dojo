---
from: go
status: draft
concept: "Keep a part of the traces"
from_way: "if rand.Float64() < 0.1 in a middleware."
native_way: "sdktrace.ParentBased(sdktrace.TraceIDRatioBased(0.1)), and the rest in the Collector."
sensei_tip: "An unsampled span still costs a call. Check span.IsRecording() before you build expensive attributes."
---

| Go world | Sampling |
| --- | --- |
| rand.Float64() | TraceIDRatioBased |
| map[traceID][]Span with a timer | tail sampling |
| IsRecording() | skip work |
| zerolog sampling | log sampling |

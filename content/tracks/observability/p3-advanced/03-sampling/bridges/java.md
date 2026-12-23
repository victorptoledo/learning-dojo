---
from: java
status: draft
concept: "Keep a part of the traces"
from_way: "You turn logging to DEBUG for one user and hope it happens again."
native_way: "The sampler decides per trace: -Dotel.traces.sampler=parentbased_traceidratio, and a Collector looks at the end."
sensei_tip: "Reservoir sampling answers a different question: a fixed number of items. Here you fix a probability, so you can count later."
---

| Java world | Sampling |
| --- | --- |
| Random.nextDouble() < 0.1 | consistent decision by trace ID |
| log level per package | policies |
| hashCode() % 10 == 0 | threshold on the trace ID |
| a sampled flag in MDC | the flag in traceparent |

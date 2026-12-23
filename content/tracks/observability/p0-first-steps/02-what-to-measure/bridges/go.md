---
from: go
status: draft
concept: "Measure what users feel"
from_way: "You look at the number of goroutines and the heap from runtime metrics."
native_way: "A middleware records rate, errors and duration; goroutine counts explain them later."
sensei_tip: "A growing goroutine count is saturation in disguise: work is waiting on something. Ask what it waits for."
---

| Go world | Choosing measurements |
| --- | --- |
| runtime.NumGoroutine | a hint of saturation |
| middleware around http.Handler | RED |
| sql.DB Stats().WaitCount | saturation of the pool |
| mean latency | p50 and p99 |

---
from: javascript
status: draft
concept: "Measure what users feel"
from_way: "You check the event loop and the memory of the process when something feels slow."
native_way: "Rate, errors and duration come first; event loop delay is the saturation signal under them."
sensei_tip: "Node has one thread for your code, so event loop delay is waiting for the CPU. It is the USE number to plot first."
---

| JavaScript world | Choosing measurements |
| --- | --- |
| event loop delay | saturation |
| res.statusCode >= 500 | errors |
| Web Vitals p75 | duration, by percentile |
| requests per second | rate |

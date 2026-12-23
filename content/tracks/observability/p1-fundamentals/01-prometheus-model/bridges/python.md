---
from: python
status: draft
concept: "Metrics with labels"
from_way: "A module-level dict or collections.Counter that you print now and then."
native_way: "prometheus_client gives Counter, Gauge and Histogram; labels(...) picks the series and inc() adds to it."
sensei_tip: "With several Gunicorn workers, each process has its own numbers. Use the library's multiprocess mode or you will scrape one at random."
---

| Python world | Prometheus |
| --- | --- |
| collections.Counter | Counter with labels |
| a global variable | Gauge |
| time.perf_counter() | Histogram.time() |
| print(stats) | GET /metrics |

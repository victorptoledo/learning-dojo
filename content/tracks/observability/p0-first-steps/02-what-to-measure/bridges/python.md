---
from: python
status: draft
concept: "Measure what users feel"
from_way: "You time a function with time.perf_counter() and print the mean of a few runs."
native_way: "You record every request's duration and read percentiles over real traffic."
sensei_tip: "statistics.mean hides the tail. Sort the durations once and look at the last 1%: that is your next bug."
---

| Python world | Choosing measurements |
| --- | --- |
| statistics.mean | p50 and p99 |
| try/except and a log | error ratio |
| Celery queue length | age of the oldest message |
| busy Gunicorn workers | saturation |

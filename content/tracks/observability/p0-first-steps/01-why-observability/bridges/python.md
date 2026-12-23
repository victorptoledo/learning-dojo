---
from: python
status: draft
concept: "Ask questions of a running system"
from_way: "You add print() or open pdb, and run the script again until you see the bug."
native_way: "The process already told you: metrics for how much, logs for what, traces for where."
sensei_tip: "If the fix starts with 'let me add a print and deploy', the event was missing a field. Add it for good."
---

| Python world | Observability |
| --- | --- |
| print() and pdb | structured events |
| logging module | logs with context |
| cProfile | continuous profiling |
| timeit around a call | a span with a duration |

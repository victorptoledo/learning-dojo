---
from: python
status: draft
concept: "Grow a metrics system"
from_way: "One process with an in-memory dict and a pickle on disk."
native_way: "A head in memory, a log for crashes, and compressed blocks for history."
sensei_tip: "Do the capacity sum in the REPL before you ask for a machine: series / interval * seconds * 1.5 / 1e9."
---

| Python world | Prometheus at scale |
| --- | --- |
| dict in memory | head |
| append-only log file | WAL |
| Parquet files by period | blocks |
| resample('1h') | downsampling |

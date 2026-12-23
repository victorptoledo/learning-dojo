---
from: go
status: draft
concept: "Ask questions of a running system"
from_way: "You curl /debug/pprof or add a log.Printf and redeploy."
native_way: "Signals are exported all the time, so the evidence of 10:02 is still there at 11:00."
sensei_tip: "pprof is already a signal. What it lacks is history: continuous profiling keeps yesterday's profile to compare with."
---

| Go world | Observability |
| --- | --- |
| net/http/pprof | profiles |
| log/slog | structured logs |
| expvar | metrics |
| context.Context | carries the trace context |

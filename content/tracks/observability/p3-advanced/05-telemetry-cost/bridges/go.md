---
from: go
status: draft
concept: "Spend telemetry on answers"
from_way: "log.Printf in a hot loop, and default collectors for everything."
native_way: "Register only the collectors you use, and keep an eye on the number of label values."
sensei_tip: "testutil.CollectAndCount in a test tells you how many series a metric makes. Make the build fail when it grows."
---

| Go world | Telemetry cost |
| --- | --- |
| pprof top | topk by metric name |
| testutil.CollectAndCount | series budget in CI |
| WithLabelValues(id) | one series per id |
| slog.LevelVar | debug on demand |

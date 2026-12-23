---
from: go
status: draft
concept: "Log events with fields"
from_way: "log.Printf(\"paid %v for %s\", amount, order)."
native_way: "slog.Info(\"payment\", \"amount\", amount, \"order_id\", order) with the JSON handler."
sensei_tip: "slog does not read the context by itself: write a small Handler that takes the trace ID from ctx, and call InfoContext."
---

| Go world | Structured logging |
| --- | --- |
| log.Printf | slog.Info with attributes |
| slog.NewJSONHandler | one JSON line per event |
| context.Context | request context |
| LogValuer | redaction by type |

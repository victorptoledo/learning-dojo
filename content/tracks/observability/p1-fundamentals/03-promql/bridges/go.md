---
from: go
status: draft
concept: "Query over series"
from_way: "A for loop over a slice, adding to a map[string]float64 by key."
native_way: "One expression: select, rate, sum by. Prometheus runs the loop for each step of the graph."
sensei_tip: "PromQL has no variables. When an expression gets long, name its parts with recording rules."
---

| Go world | PromQL |
| --- | --- |
| if s.Code >= 500 | {code=~"5.."} |
| totals[route] += v | sum by (route) |
| v, ok := m[key] | absent(...) |
| a named function | recording rule |

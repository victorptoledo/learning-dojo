---
from: java
status: draft
concept: "Query over series"
from_way: "You stream a list, group it with Collectors.groupingBy and sum each group."
native_way: "sum by (route) (rate(...)) does the same to every point in time at once."
sensei_tip: "There is no loop over time in PromQL. Write what you want at one instant and it is evaluated at each step."
---

| Java world | PromQL |
| --- | --- |
| filter(...) | {label="value"} |
| groupingBy(route, summing) | sum by (route) |
| Optional.orElse(0) | or ... * 0 |
| a cached result | recording rule |

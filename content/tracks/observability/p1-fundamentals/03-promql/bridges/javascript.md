---
from: javascript
status: draft
concept: "Query over series"
from_way: "You filter and reduce arrays of objects into totals per key."
native_way: "A selector is the filter and sum by is the reduce, applied to every series that matches."
sensei_tip: "Labels are the keys of the result. If two sides have different keys, nothing pairs and the graph is empty."
---

| JavaScript world | PromQL |
| --- | --- |
| array.filter() | {label="value"} |
| Object.groupBy + reduce | sum by (label) |
| sort().slice(0, 5) | topk(5, ...) |
| value ?? 0 | or ... * 0 |

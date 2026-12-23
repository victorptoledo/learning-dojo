---
from: csharp
status: draft
concept: "Query over series"
from_way: "LINQ: Where, GroupBy, Sum, and a Join on a key."
native_way: "Matchers, by clauses and vector matching cover the same ground over time series."
sensei_tip: "on (...) group_left is a many-to-one join. Read it as: the left side has more rows, and takes extra columns from the right."
---

| C# world | PromQL |
| --- | --- |
| Where(...) | {label="value"} |
| GroupBy(...).Sum() | sum by (label) |
| Join on a key | on (...) group_left |
| DefaultIfEmpty(0) | or ... * 0 |

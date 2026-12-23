---
from: python
status: draft
concept: "Query over series"
from_way: "You load a DataFrame, use groupby and diff, and divide two columns."
native_way: "PromQL works on labelled vectors: selection, rate, aggregation and division, aligned by labels."
sensei_tip: "Dividing two DataFrames with different indexes gives NaN. PromQL drops the row without a word, so check for missing series."
---

| Python world | PromQL |
| --- | --- |
| df[df.code >= 500] | {code=~"5.."} |
| df.groupby('route').sum() | sum by (route) |
| df.diff() | rate(...[5m]) |
| fillna(0) | or ... * 0 |

---
from: javascript
status: draft
concept: "See which code burns the CPU"
from_way: "The Performance tab in devtools, or node --prof."
native_way: "The same flame chart, taken in production all the time and kept with the version."
sensei_tip: "Devtools draws a flame chart, where left to right is time. A flame graph merges equal stacks and has no time. Do not mix them up."
---

| JavaScript world | Profiling |
| --- | --- |
| Performance tab | CPU profile |
| node --cpu-prof | one profile |
| heap snapshot | heap profile |
| (idle) in the chart | waiting: use a trace |

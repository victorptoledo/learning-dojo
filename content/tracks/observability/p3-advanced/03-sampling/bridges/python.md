---
from: python
status: draft
concept: "Keep a part of the traces"
from_way: "if random.random() < 0.1: log(...)."
native_way: "The number comes from the trace ID, so that every service gets the same answer."
sensei_tip: "random.random() in two services gives two answers. int(trace_id[-13:], 16) / 16**13 gives one, for everybody."
---

| Python world | Sampling |
| --- | --- |
| random.random() | trace ID as a number |
| DataFrame.sample(frac) | head sampling |
| filter after a groupby | tail sampling |
| weights in an average | 1 / probability |

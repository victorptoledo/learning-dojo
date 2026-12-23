---
from: python
status: draft
concept: "See which code burns the CPU"
from_way: "cProfile around a script, sorted by cumulative time."
native_way: "A sampler such as py-spy looks at the running process from outside, without a restart."
sensei_tip: "cProfile measures each call and slows down small functions most, so its picture is distorted. A sampler does not have that bias."
---

| Python world | Profiling |
| --- | --- |
| cProfile | sampling profiler |
| snakeviz | flame graph |
| tracemalloc | heap profile |
| py-spy dump | one stack sample |

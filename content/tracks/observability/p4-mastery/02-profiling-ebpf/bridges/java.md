---
from: java
status: draft
concept: "See which code burns the CPU"
from_way: "You take three thread dumps with jstack and compare them by eye."
native_way: "A profiler takes a hundred of those per second and draws them."
sensei_tip: "Old profilers only sampled at safepoints and blamed the wrong method. JFR and async-profiler do not have that problem."
---

| Java world | Profiling |
| --- | --- |
| jstack three times | a sampling profiler |
| Java Flight Recorder | continuous profiling |
| async-profiler -e wall | wall-clock profile |
| heap dump | heap profile |

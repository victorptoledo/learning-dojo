---
from: go
status: draft
concept: "See which code burns the CPU"
from_way: "go tool pprof http://host/debug/pprof/profile during the incident."
native_way: "A profile every few seconds from all instances, stored, with -diff_base for free."
sensei_tip: "pprof labels (pprof.Do) split a profile by route or tenant. Few people use them, and they answer 'whose CPU is it?'."
---

| Go world | Profiling |
| --- | --- |
| pprof -http | flame graph |
| -diff_base | differential flame graph |
| block and mutex profiles | off-CPU |
| pprof.Do labels | slicing by tenant |

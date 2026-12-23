---
from: go
status: draft
concept: "Grow a metrics system"
from_way: "A single binary with an embedded store such as bbolt."
native_way: "That is Prometheus: one Go binary and a directory. Scale by running more of them."
sensei_tip: "You can import its TSDB and promql packages in tools and tests. The storage format is the same."
---

| Go world | Prometheus at scale |
| --- | --- |
| embedded store | TSDB |
| consistent hashing | hashmod |
| channel with a disk spill | remote write from the WAL |
| client-go informers | Kubernetes discovery |

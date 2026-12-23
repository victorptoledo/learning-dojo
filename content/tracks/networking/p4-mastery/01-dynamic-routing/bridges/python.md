---
from: python
status: draft
concept: "Learning routes from others"
from_way: "Service discovery: instances register, and clients learn where to go."
native_way: "Routers announce what they reach, withdraw it when it fails, and each one decides by itself."
sensei_tip: "min(routes, key=lambda r: (-r.local_pref, len(r.as_path))) is most of BGP; heapq and thirty lines are most of OSPF."
---

| Python | On the network |
| --- | --- |
| `min(routes, key=…)` with a tuple | the steps of the best path |
| Dijkstra with `heapq` | OSPF's SPF calculation |
| NetworkX `shortest_path` | what every OSPF router computes |
| `exabgp` | a BGP speaker that you control from a script |

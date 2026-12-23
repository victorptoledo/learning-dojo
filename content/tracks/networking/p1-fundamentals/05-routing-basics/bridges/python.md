---
from: python
status: draft
concept: "Choosing the next hop"
from_way: "Your code connects to an address and never sees a route; OSError: Network is unreachable is all it says."
native_way: "The kernel looks up the longest prefix in its table for each packet."
sensei_tip: "max((n for n in table if ip in n), key=lambda n: n.prefixlen) is a complete routing decision; routers do the same with hardware."
---

| Python | On the network |
| --- | --- |
| `max(matches, key=prefixlen)` | longest prefix match |
| `OSError: [Errno 101]` | no route in the local table |
| `sys.setrecursionlimit` | the TTL: a limit against loops |
| a UDP `connect` then `getsockname()` | which source address the route picks |

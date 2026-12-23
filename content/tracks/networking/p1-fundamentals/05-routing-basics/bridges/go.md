---
from: go
status: draft
concept: "Choosing the next hop"
from_way: "Your code dials an address and never sees a route; 'network is unreachable' is all it says."
native_way: "The kernel looks up the longest prefix in its table for each packet."
sensei_tip: "http.ServeMux also prefers the most specific pattern, whatever the order of registration: it is the same rule as a routing table."
---

| Go | On the network |
| --- | --- |
| `http.ServeMux` patterns | longest prefix match |
| `syscall.ENETUNREACH` | no route in the local table |
| `ipv4.NewPacketConn(c).SetTTL(n)` | one step of traceroute |
| `context` with a deadline | a limit, like the TTL, but in time |

---
from: java
status: draft
concept: "Choosing the next hop"
from_way: "Your code connects to an address and never sees a route; a NoRouteToHostException is all it says."
native_way: "The kernel looks up the longest prefix in its table for each packet."
sensei_tip: "TreeMap.floorEntry is a tempting way to match prefixes, but it finds the closest start, not the longest match: nested prefixes break it."
---

| Java | On the network |
| --- | --- |
| Spring MVC choosing the most specific path pattern | longest prefix match |
| `NoRouteToHostException` | ICMP host unreachable, or no route |
| `InetAddress.isReachable(ms)` | a kind of ping, often misleading |
| a recursion with a depth limit | the TTL |

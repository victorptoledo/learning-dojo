---
from: java
status: draft
concept: "Learning routes from others"
from_way: "Service discovery with Eureka or Consul: instances register, and clients learn where to go."
native_way: "Routers announce what they reach, withdraw it when it fails, and each one decides by itself."
sensei_tip: "Think of BGP's best path as a Comparator chain: comparing(localPref).reversed().thenComparing(pathLength)… with MED as the one step that does not fit."
---

| Java | On the network |
| --- | --- |
| `Comparator.thenComparing` | the steps of the best path |
| Eureka heartbeats | hello messages and hold timers |
| a gossiped map of the cluster | OSPF flooding |
| `@Priority` | local preference |

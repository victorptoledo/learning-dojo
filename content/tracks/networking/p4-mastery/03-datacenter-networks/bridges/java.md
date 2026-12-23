---
from: java
status: draft
concept: "The network under your deployment"
from_way: "You deploy a jar, and 'the network' is a hostname in application.yml."
native_way: "Overlays, hashes, NAT and filters stand between that name and the other process."
sensei_tip: "200 lazy-loaded JPA queries at 1 ms each are 200 ms: an N+1 problem is a network problem as soon as the database is in another zone."
---

| Java | On the network |
| --- | --- |
| `Math.floorMod(hash, n)` | ECMP choosing a path |
| a dynamic `Proxy` | a Service: an address with nobody behind it |
| a wrapper object | VXLAN: a packet in a packet |
| a gRPC channel with `round_robin` | balancing that a Service cannot do |

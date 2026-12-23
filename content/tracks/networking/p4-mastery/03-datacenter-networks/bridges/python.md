---
from: python
status: draft
concept: "The network under your deployment"
from_way: "You deploy a container, and 'the network' is a hostname in an environment variable."
native_way: "Overlays, hashes, NAT and filters stand between that name and the other process."
sensei_tip: "A loop of 200 queries at 1 ms each is 200 ms: use select_related, a batch or a pipeline before asking for a faster network."
---

| Python | On the network |
| --- | --- |
| `hash(five_tuple) % n` | ECMP choosing a path |
| a `Mock` with a real address behind it | a Service: nobody owns the address |
| `ip_network(a).overlaps(b)` | can I peer these two VPCs? |
| `redis.pipeline()` | one round trip instead of many |

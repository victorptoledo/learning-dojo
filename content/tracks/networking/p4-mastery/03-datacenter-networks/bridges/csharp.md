---
from: csharp
status: draft
concept: "The network under your deployment"
from_way: "You deploy a container, and 'the network' is a connection string in appsettings."
native_way: "Overlays, hashes, NAT and filters stand between that name and the other process."
sensei_tip: "200 lazy-loaded EF Core queries at 1 ms each are 200 ms: use Include or a projection before asking for a faster network."
---

| C# | On the network |
| --- | --- |
| `HashCode.Combine(…) % n` | ECMP choosing a path |
| an interface resolved by the container | a Service: a name with implementations behind |
| a `Stream` around a `Stream` | VXLAN: a packet in a packet |
| `IPNetwork.Contains` | is this address in my subnet? |

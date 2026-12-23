---
from: csharp
status: draft
concept: "Choosing the next hop"
from_way: "Your code connects to an address and never sees a route; SocketError.NetworkUnreachable is all it says."
native_way: "The kernel looks up the longest prefix in its table for each packet."
sensei_tip: "System.Net.NetworkInformation.Ping lets you set the TTL in PingOptions: a loop over it is a traceroute in ten lines."
---

| C# | On the network |
| --- | --- |
| ASP.NET choosing the most specific endpoint | longest prefix match |
| `SocketError.NetworkUnreachable` | no route in the local table |
| `new PingOptions(ttl, true)` | one step of traceroute |
| `IPStatus.TtlExpired` | ICMP time exceeded |

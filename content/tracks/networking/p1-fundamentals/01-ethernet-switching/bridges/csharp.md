---
from: csharp
status: draft
concept: "Finding the neighbour on the same network"
from_way: ".NET starts at IP; NetworkInterface shows the physical address if you ask."
native_way: "The kernel asks with ARP, keeps the answer in its neighbour table and builds the frame."
sensei_tip: "SocketError.HostUnreachable for an address of your own subnet usually means that ARP got no answer: check the VLAN of the port."
---

| C# | On the network |
| --- | --- |
| `NetworkInterface.GetPhysicalAddress()` | your MAC address |
| a `Dictionary` that fills as you use it | the switch's MAC table |
| `MemoryCache` with an expiry | the ARP cache, `arp -a` |
| `SocketError.HostUnreachable` | ARP without an answer |

---
from: java
status: draft
concept: "Finding the neighbour on the same network"
from_way: "The JVM never shows a MAC address unless you ask NetworkInterface for it; sockets start at IP."
native_way: "The kernel asks with ARP, keeps the answer in its neighbour table and builds the frame."
sensei_tip: "A NoRouteToHostException for an address of your own subnet usually means that ARP got no answer: the host is off, or in another VLAN."
---

| Java | On the network |
| --- | --- |
| `NetworkInterface.getHardwareAddress()` | your MAC address, `ip link` |
| `NetworkInterface.getMTU()` | the MTU of the interface |
| a `HashMap` that fills as you use it | the switch's MAC table |
| `NoRouteToHostException` in your own subnet | ARP without an answer |

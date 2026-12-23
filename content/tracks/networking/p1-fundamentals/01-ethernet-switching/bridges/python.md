---
from: python
status: draft
concept: "Finding the neighbour on the same network"
from_way: "The socket module starts at IP; you only see frames with raw sockets or a library such as scapy."
native_way: "The kernel asks with ARP, keeps the answer in its neighbour table and builds the frame."
sensei_tip: "OSError: [Errno 113] No route to host, for an address of your own subnet, usually means that ARP got no answer."
---

| Python | On the network |
| --- | --- |
| `uuid.getnode()` | a MAC address as a 48-bit number |
| a `dict` that fills as you use it | the switch's MAC table |
| `functools.lru_cache` with an expiry | the ARP cache, `ip neigh` |
| `scapy.ARP()` | building the question yourself, in a lab |

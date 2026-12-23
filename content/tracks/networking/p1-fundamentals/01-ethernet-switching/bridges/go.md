---
from: go
status: draft
concept: "Finding the neighbour on the same network"
from_way: "The net package starts at IP; net.Interfaces shows hardware addresses and MTUs."
native_way: "The kernel asks with ARP, keeps the answer in its neighbour table and builds the frame."
sensei_tip: "'connect: no route to host' for an address of your own subnet usually means that ARP got no answer, not a missing route."
---

| Go | On the network |
| --- | --- |
| `net.Interfaces()` | interfaces with `HardwareAddr` and `MTU` |
| `net.ParseMAC(text)` | the kata you have just written |
| a `map` that fills as you use it | the switch's MAC table |
| `syscall.EHOSTUNREACH` | ARP without an answer |

---
from: javascript
status: draft
concept: "Finding the neighbour on the same network"
from_way: "Browsers hide the local network completely, and Node.js starts at TCP and UDP."
native_way: "The kernel asks with ARP, keeps the answer in its neighbour table and builds the frame."
sensei_tip: "EHOSTUNREACH for an address of your own subnet usually means that ARP got no answer, not that a route is missing."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `os.networkInterfaces()` | addresses, prefixes and MACs, `ip addr` |
| a `Map` that fills as you use it | the switch's MAC table |
| an event sent to every listener | a broadcast: everyone in the VLAN reads it |
| `EHOSTUNREACH` | ARP without an answer |

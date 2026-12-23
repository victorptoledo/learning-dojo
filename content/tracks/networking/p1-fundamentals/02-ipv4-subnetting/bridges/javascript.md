---
from: javascript
status: draft
concept: "Addresses, prefixes and ranges"
from_way: "Node.js has net.BlockList and net.isIPv4; for subnets people install ipaddr.js."
native_way: "An address with a prefix is a number and a mask; membership is one AND and one comparison."
sensei_tip: "Bitwise operators work on signed 32-bit integers: use >>> 0 at the end, or 192.168.0.1 becomes a negative number."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `net.isIPv4(text)` | is it an address? |
| `blockList.addSubnet("10.0.0.0", 8)` | a CIDR in a filter |
| `((ip & mask) >>> 0) === network` | is it my neighbour? |
| `os.networkInterfaces()[n][0].cidr` | your address with its prefix |

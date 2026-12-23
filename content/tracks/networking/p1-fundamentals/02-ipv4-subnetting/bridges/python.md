---
from: python
status: draft
concept: "Addresses, prefixes and ranges"
from_way: "ipaddress has the types for it: IPv4Address, IPv4Network and IPv4Interface."
native_way: "The same arithmetic that routers do, with names."
sensei_tip: "IPv4Network('10.0.5.77/26') raises ValueError because host bits are set; pass strict=False, or use ip_interface when you have a host's address."
---

| Python | On the network |
| --- | --- |
| `ip_interface("10.0.5.77/26").network` | 10.0.5.64/26 |
| `ip_address(a) in ip_network(n)` | is it my neighbour? |
| `net.subnets(new_prefix=28)` | splitting a block |
| `collapse_addresses(nets)` | summarising routes |

---
from: go
status: draft
concept: "Addresses, prefixes and ranges"
from_way: "net/netip has Addr and Prefix as small comparable values."
native_way: "The same arithmetic that routers do, with names."
sensei_tip: "netip.ParsePrefix keeps host bits: call Masked() before comparing or using it as a map key."
---

| Go | On the network |
| --- | --- |
| `netip.MustParsePrefix("10.0.5.77/26").Masked()` | 10.0.5.64/26 |
| `prefix.Contains(addr)` | is it my neighbour? |
| `prefix.Overlaps(other)` | do two plans collide? |
| `addr.IsPrivate()` | RFC 1918 or the IPv6 equivalent |

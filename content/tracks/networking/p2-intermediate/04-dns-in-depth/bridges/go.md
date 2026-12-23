---
from: go
status: draft
concept: "Turning names into addresses"
from_way: "net.LookupHost, net.LookupMX and friends, with a resolver written in Go and no cache."
native_way: "A chain of caches with TTLs, from the authoritative server to your process."
sensei_tip: "A *net.DNSError has IsNotFound and IsTemporary: retry only the second."
---

| Go | On the network |
| --- | --- |
| `net.DNSError.IsNotFound` | NXDOMAIN or no answer |
| `net.LookupMX(name)` | `dig name MX` |
| `net.Resolver{PreferGo: true}` | ask the servers directly |
| `GODEBUG=netdns=2` | print which resolver is used |

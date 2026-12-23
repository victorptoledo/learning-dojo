---
from: csharp
status: draft
concept: "Turning names into addresses"
from_way: "Dns.GetHostAddressesAsync(host), with no cache in .NET."
native_way: "A chain of caches with TTLs, from the authoritative server to your process."
sensei_tip: "A singleton HttpClient keeps its connections, and with them the old address, forever: set PooledConnectionLifetime to a few minutes."
---

| C# | On the network |
| --- | --- |
| `SocketError.HostNotFound` | NXDOMAIN |
| `SocketError.TryAgain` | SERVFAIL or no answer |
| `Dns.GetHostEntryAsync(ip)` | a reverse lookup, `dig -x` |
| `PooledConnectionLifetime` | how soon a DNS change is noticed |

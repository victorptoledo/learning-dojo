---
from: python
status: draft
concept: "Turning names into addresses"
from_way: "socket.getaddrinfo(host, port), with no cache, and dnspython for anything beyond addresses."
native_way: "A chain of caches with TTLs, from the authoritative server to your process."
sensei_tip: "getaddrinfo blocks the thread: in asyncio use loop.getaddrinfo, or one slow DNS server stops every task."
---

| Python | On the network |
| --- | --- |
| `socket.gaierror` | NXDOMAIN, no answer or SERVFAIL: ask `dig` which |
| `socket.getaddrinfo` | `getent hosts`: includes /etc/hosts |
| `dns.resolver.resolve(name, "MX")` | `dig name MX` |
| a long-lived `Session` | keeps the old address until its connections close |

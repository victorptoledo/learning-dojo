---
from: go
status: draft
concept: "Code that meets an IPv6 address"
from_way: "netip.Addr covers both, and net.Dial already races the two families."
native_way: "One host has several addresses with different scopes, and DNS returns both families."
sensei_tip: "Build host:port with net.JoinHostPort, never with fmt.Sprintf(\"%s:%d\"): only the first puts the brackets."
---

| Go | On the network |
| --- | --- |
| `addr.IsLinkLocalUnicast()` | `fe80::/10` |
| `net.JoinHostPort(host, "443")` | `[2001:db8::42]:443` |
| `net.Dialer.FallbackDelay` | the head start of Happy Eyeballs |
| `addr.Unmap()` | IPv4 hidden inside IPv6 |

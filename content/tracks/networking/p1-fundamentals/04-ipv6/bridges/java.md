---
from: java
status: draft
concept: "Code that meets an IPv6 address"
from_way: "InetAddress covers both, with Inet4Address and Inet6Address below it."
native_way: "One host has several addresses with different scopes, and DNS returns both families."
sensei_tip: "InetAddress.getByName returns only one address; with dual stack, use getAllByName and try them in turn, or let HttpClient connect by name."
---

| Java | On the network |
| --- | --- |
| `Inet6Address.isLinkLocalAddress()` | `fe80::/10` |
| `InetAddress.getAllByName(host)` | the `A` and `AAAA` records |
| `-Djava.net.preferIPv4Stack=true` | hides IPv6: remove it before you migrate |
| `new URI("https://[2001:db8::42]:8443/")` | brackets around the address |

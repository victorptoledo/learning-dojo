---
from: python
status: draft
concept: "Code that meets an IPv6 address"
from_way: "ipaddress handles both versions with the same functions, and sockets need the right family."
native_way: "One host has several addresses with different scopes, and DNS returns both families."
sensei_tip: "socket.create_connection tries every address from getaddrinfo; building an AF_INET socket by hand quietly removes IPv6."
---

| Python | On the network |
| --- | --- |
| `ip_address("2001:db8::1").compressed` | the short form of RFC 5952 |
| `ip_address(a) == ip_address(b)` | compare values, not strings |
| `socket.create_server(("", 80), family=AF_INET6, dualstack_ipv6=True)` | listen on both |
| `ip_network(f"{a}/64", strict=False)` | the key for a rate limit |

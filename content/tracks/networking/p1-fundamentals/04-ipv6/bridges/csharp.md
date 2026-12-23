---
from: csharp
status: draft
concept: "Code that meets an IPv6 address"
from_way: "IPAddress covers both; AddressFamily tells them apart."
native_way: "One host has several addresses with different scopes, and DNS returns both families."
sensei_tip: "Clients of a dual-mode socket appear as ::ffff:10.0.0.5: call MapToIPv4() before you compare them with an allow-list."
---

| C# | On the network |
| --- | --- |
| `address.IsIPv6LinkLocal` | `fe80::/10` |
| `Dns.GetHostAddressesAsync(host)` | the `A` and `AAAA` records |
| `TcpListener.Create(port)` | listens on both |
| `IPAddress.Parse(a).Equals(IPAddress.Parse(b))` | compare values, not strings |

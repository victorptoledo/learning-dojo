---
from: csharp
status: draft
concept: "Packets wrapped in packets"
from_way: "A DelegatingHandler wraps another and keeps its interface."
native_way: "A tunnel wraps a packet in a packet, and each wrapper needs room for its own header."
sensei_tip: "If small queries work over the VPN and large results hang, suspect the MTU before the driver."
---

| C# | On the network |
| --- | --- |
| `DelegatingHandler` | encapsulation |
| SSH.NET's `ForwardedPortLocal` | `ssh -L` |
| `new WebProxy("socks5://localhost:1080")` | use the proxy of `ssh -D` |
| `GetIPv4Properties().Mtu` | 1420 on a WireGuard interface |

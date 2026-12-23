---
from: go
status: draft
concept: "Packets wrapped in packets"
from_way: "http.Handler middleware wraps a handler and keeps its interface."
native_way: "A tunnel wraps a packet in a packet, and each wrapper needs room for its own header."
sensei_tip: "WireGuard has an implementation in Go that runs without root in your own process (wireguard-go with netstack): Tailscale's tsnet is built on it."
---

| Go | On the network |
| --- | --- |
| middleware around an `http.Handler` | encapsulation |
| `ssh.Client.Dial("tcp", addr)` | `ssh -L` |
| `proxy.SOCKS5(…)` in `x/net` | use the proxy of `ssh -D` |
| `net.Interface.MTU` | 1420 on a WireGuard interface |

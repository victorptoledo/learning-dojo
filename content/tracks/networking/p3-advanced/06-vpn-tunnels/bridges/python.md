---
from: python
status: draft
concept: "Packets wrapped in packets"
from_way: "A decorator wraps a function and keeps its interface."
native_way: "A tunnel wraps a packet in a packet, and each wrapper needs room for its own header."
sensei_tip: "requests supports socks5h://: with the h the name is resolved at the far end of the tunnel, which is what internal names need."
---

| Python | On the network |
| --- | --- |
| `@wraps` around a function | encapsulation |
| `sshtunnel.SSHTunnelForwarder` | `ssh -L` |
| `proxies={"https": "socks5h://localhost:1080"}` | use the proxy of `ssh -D` |
| `setsockopt(IPPROTO_TCP, TCP_MAXSEG, n)` | clamp the MSS of one socket |

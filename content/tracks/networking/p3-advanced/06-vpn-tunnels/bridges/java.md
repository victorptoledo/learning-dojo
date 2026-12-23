---
from: java
status: draft
concept: "Packets wrapped in packets"
from_way: "A decorator wraps an object with the same interface; streams are wrapped in streams."
native_way: "A tunnel wraps a packet in a packet, and each wrapper needs room for its own header."
sensei_tip: "If a JDBC query with few rows works over the VPN and one with many rows hangs, suspect the MTU before the driver."
---

| Java | On the network |
| --- | --- |
| `new GZIPOutputStream(new CipherOutputStream(…))` | encapsulation |
| JSch or `ssh -L` for a database | a TCP tunnel |
| `-DsocksProxyHost=localhost` | use the proxy of `ssh -D` |
| `NetworkInterface.getMTU()` | 1420 on a WireGuard interface |

---
from: javascript
status: draft
concept: "Packets wrapped in packets"
from_way: "Middleware wraps a handler and keeps its interface."
native_way: "A tunnel wraps a packet in a packet, and each wrapper needs room for its own header."
sensei_tip: "If small API calls work over the VPN and a large JSON hangs, suspect the MTU before your code."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| middleware around a handler | encapsulation |
| the `ssh2` package's `forwardOut` | `ssh -L` |
| `SocksProxyAgent` | use the proxy of `ssh -D` |
| ngrok or `cloudflared` | `ssh -R`: publish a local port |

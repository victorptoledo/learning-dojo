---
from: csharp
status: draft
concept: "Things in the middle that change or drop packets"
from_way: "An SqlConnection from the pool that 'suddenly' fails after a quiet night."
native_way: "A NAT or firewall on the path forgot the idle connection."
sensei_tip: "SocketsHttpHandler.PooledConnectionIdleTimeout should be shorter than the idle timer of the box in the middle."
---

| C# | On the network |
| --- | --- |
| `SocketOptionName.TcpKeepAliveTime` | make it shorter than the timer |
| `PooledConnectionIdleTimeout` | close before the firewall forgets |
| a `MemoryCache` with sliding expiration | the conntrack table, exactly |
| `FallbackPolicy` that denies | default deny |

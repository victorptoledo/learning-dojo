---
from: csharp
status: draft
concept: "Living behind a proxy"
from_way: "HttpContext.Connection.RemoteIpAddress in Kestrel, behind YARP, IIS or a cloud balancer."
native_way: "Several connections in a chain, each with its own timers and headers."
sensei_tip: "UseForwardedHeaders ignores the headers until you list your proxies in KnownProxies or KnownNetworks. Clearing both lists trusts everybody."
---

| C# | On the network |
| --- | --- |
| `UseForwardedHeaders` | read `X-Forwarded-For` from the right |
| `ForwardLimit` | how many proxies to skip |
| `KestrelServerLimits.KeepAliveTimeout` | longer than the proxy's idle timer |
| `IHostApplicationLifetime.ApplicationStopping` | draining |

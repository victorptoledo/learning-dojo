---
from: csharp
status: draft
concept: "Running an ASP.NET Core service behind a proxy"
from_way: "IIS with web.config transforms per environment."
native_way: "Kestrel behind nginx, YARP or a load balancer, configured by environment variables and the options pattern."
sensei_tip: "app.UseForwardedHeaders with KnownProxies or KnownNetworks set; ValidateOnStart on options so missing configuration stops the app at startup."
---

| IIS | Kestrel behind a proxy |
| --- | --- |
| `web.config` transforms | `ASPNETCORE_` and app variables |
| IIS bindings | `ASPNETCORE_URLS` / `PORT` |
| `HttpContext.Connection.RemoteIpAddress` | after `UseForwardedHeaders` |

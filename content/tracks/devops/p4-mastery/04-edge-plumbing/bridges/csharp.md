---
from: csharp
status: draft
concept: "Proxies, mesh, logs and artifacts"
from_way: "IIS in front of the app, logs in files, deployments from Visual Studio publish."
native_way: "Kestrel behind a reverse proxy or YARP, Serilog JSON to stdout, pipeline-built images promoted by digest."
sensei_tip: "UseForwardedHeaders with KnownProxies or KnownNetworks makes HttpContext.Connection.RemoteIpAddress the real client; without them, the header is ignored for safety."
---

| .NET habit | Platform equivalent |
| --- | --- |
| IIS reverse proxy | Nginx, Envoy or YARP |
| Serilog file sinks | JSON console output and a collector |
| Visual Studio publish | CI builds, registry promotes |
| Polly in each service | mesh resilience, or Polly with care |

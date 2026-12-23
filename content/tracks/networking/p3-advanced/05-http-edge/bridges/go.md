---
from: go
status: draft
concept: "Living behind a proxy"
from_way: "r.RemoteAddr in net/http, and httputil.ReverseProxy when you write the proxy yourself."
native_way: "Several connections in a chain, each with its own timers and headers."
sensei_tip: "http.Server has no timeouts by default: set ReadHeaderTimeout and IdleTimeout, the second longer than the proxy's."
---

| Go | On the network |
| --- | --- |
| `r.RemoteAddr` | the address of the last proxy |
| `http.Server.IdleTimeout` | longer than the proxy's idle timer |
| `server.Shutdown(ctx)` | draining |
| `ReverseProxy.Rewrite` with `SetXForwarded()` | write the header without trusting the old one |

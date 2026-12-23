---
from: javascript
status: draft
concept: "Living behind a proxy"
from_way: "req.ip in Express, and a Node.js server behind NGINX or a cloud balancer."
native_way: "Several connections in a chain, each with its own timers and headers."
sensei_tip: "Node.js closes idle connections after 5 seconds: set server.keepAliveTimeout above the balancer's idle timeout, or you will see random 502s."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `app.set("trust proxy", 2)` | how many proxies to skip from the right |
| `server.keepAliveTimeout = 65_000` | longer than the proxy's idle timer |
| `server.close()` on `SIGTERM` | draining |
| the `ws` package's `ping()` | keeps the proxy from closing |

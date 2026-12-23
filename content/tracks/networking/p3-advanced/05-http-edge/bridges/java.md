---
from: java
status: draft
concept: "Living behind a proxy"
from_way: "HttpServletRequest.getRemoteAddr() and a server behind NGINX or a cloud balancer."
native_way: "Several connections in a chain, each with its own timers and headers."
sensei_tip: "Spring Boot's server.forward-headers-strategy=native trusts the headers only from internal proxies; check that yours is in the list."
---

| Java | On the network |
| --- | --- |
| `request.getRemoteAddr()` | the address of the last proxy |
| `server.tomcat.keep-alive-timeout` | must be longer than the proxy's idle timer |
| `server.shutdown=graceful` | draining |
| `HttpClient.newBuilder().proxy(…)` | a forward proxy, with `CONNECT` |

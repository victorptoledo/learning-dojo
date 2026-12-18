---
from: javascript
status: draft
concept: "Distributed applications"
from_way: "Node services behind an API gateway, calling each other with fetch and environment-variable URLs."
native_way: "Spring Cloud Gateway, discovery with client-side balancing, central configuration and circuit breakers in the framework."
sensei_tip: "opossum is the Node circuit breaker; its open, half-open and closed events map one to one to Resilience4j's state transitions."
---

| Node.js | Spring Cloud |
| --- | --- |
| `fetch(url, { signal: AbortSignal.timeout(ms) })` | `RestClient` read timeout |
| opossum `new CircuitBreaker(fn, options)` | Spring Cloud Circuit Breaker |
| an Express gateway with http-proxy-middleware | Spring Cloud Gateway |
| `process.env.ORDERS_URL` | discovery (`lb://orders`) |
| dotenv files per environment | Config Server profiles |

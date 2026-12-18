---
from: go
status: draft
concept: "Distributed applications"
from_way: "Go services that rely on Kubernetes Services or Consul for discovery and on libraries such as sony/gobreaker for resilience."
native_way: "Spring Cloud projects that put those concerns in the application framework, configured by properties."
sensei_tip: "sony/gobreaker's Settings (MaxRequests, Interval, Timeout, ReadyToTrip) are the same knobs as a Resilience4j circuit breaker configuration."
---

| Go | Spring Cloud |
| --- | --- |
| `http.Client{Timeout: ...}` | `RestClient` timeouts |
| sony/gobreaker | Spring Cloud Circuit Breaker |
| Consul API lookups | Spring Cloud Consul |
| a reverse proxy with `httputil` | Spring Cloud Gateway |
| flags and env vars | Config Server |

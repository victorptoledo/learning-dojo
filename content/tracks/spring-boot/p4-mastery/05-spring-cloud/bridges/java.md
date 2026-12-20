---
from: java
status: draft
concept: "Distributed applications in Spring"
from_way: "One Spring Boot application with RestClient calls to fixed URLs and properties in application.yml."
native_way: "Spring Cloud: a gateway at the edge, services found through discovery, configuration served centrally, and resilience around every remote call."
sensei_tip: "Resilience4j works without Spring Cloud too: CircuitBreaker.decorateSupplier(breaker, supplier) is the plain-Java form of what CircuitBreakerFactory.run does."
---

| Single application | Spring Cloud |
| --- | --- |
| `RestClient.create("http://10.0.0.5:8080")` | `@LoadBalanced RestClient.Builder` and `http://orders` |
| `application.yml` in the jar | Config Server or platform config via `spring.config.import` |
| a `@RestController` that forwards requests | Spring Cloud Gateway routes |
| try/catch around a call | `CircuitBreakerFactory.create(...).run(call, fallback)` |
| OpenFeign `@FeignClient` | HTTP interfaces with `@HttpExchange` |

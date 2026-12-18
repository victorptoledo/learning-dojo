---
from: python
status: draft
concept: "Distributed applications"
from_way: "FastAPI or Django services calling each other with httpx at configured URLs, with Kubernetes or Consul doing discovery."
native_way: "Spring Cloud projects that put gateway, discovery, configuration and resilience into the application framework."
sensei_tip: "pybreaker and tenacity are the Python counterparts of Resilience4j's circuit breaker and retry; the state machine is identical."
---

| Python | Spring Cloud |
| --- | --- |
| `httpx.Client(timeout=...)` | `RestClient` with connect and read timeouts |
| tenacity `@retry(wait=wait_random_exponential())` | Resilience4j retry or `@Retryable` |
| pybreaker `CircuitBreaker` | Spring Cloud Circuit Breaker |
| python-consul service lookup | Spring Cloud Consul discovery |
| environment variables from the platform | Config Server or `spring.config.import` |

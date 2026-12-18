---
from: csharp
status: draft
concept: "Distributed applications"
from_way: "ASP.NET Core services with HttpClientFactory, Polly policies and YARP as a gateway."
native_way: "The same building blocks in Spring Cloud: Gateway, LoadBalancer, Config and Circuit Breaker."
sensei_tip: "Polly's resilience pipeline (timeout, retry, circuit breaker) and .NET Aspire service discovery are the closest match; the order of strategies matters in both."
---

| .NET | Spring Cloud |
| --- | --- |
| YARP | Spring Cloud Gateway |
| `Microsoft.Extensions.ServiceDiscovery` | Spring Cloud discovery and LoadBalancer |
| Polly `AddResilienceHandler` | Resilience4j through Spring Cloud Circuit Breaker |
| Azure App Configuration | Spring Cloud Config |
| Refit typed clients | HTTP interfaces |

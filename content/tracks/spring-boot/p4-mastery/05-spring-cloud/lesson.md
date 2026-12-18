# Spring Cloud: Gateways, Discovery, Configuration and Resilience

Once an application becomes several services, the same problems appear in every one of them:
how does a service find the others, where does configuration live, how do requests from the
outside reach the right service, and what happens when a dependency is slow or down? **Spring
Cloud** is a family of projects that solve these problems the Spring way. Many of them overlap
with what a platform such as Kubernetes already gives you, so the skill is less "add every
starter" than knowing which problem each one solves and who in your stack already solves it.

## The map

| Problem | Spring Cloud project | Platform alternative |
| --- | --- | --- |
| One entry point: routing, auth, rate limits | **Spring Cloud Gateway** (server WebFlux or server Web MVC) | an ingress controller or managed API gateway |
| Finding instances of a service | **Discovery**: Eureka, Consul, or Kubernetes through `spring-cloud-kubernetes` | Kubernetes Services and DNS |
| Choosing an instance per call | **Spring Cloud LoadBalancer** | kube-proxy or a service mesh |
| Central, versioned configuration | **Spring Cloud Config** (Git-backed server), or Vault, Consul | ConfigMaps and Secrets |
| Calling other services declaratively | **OpenFeign** (in maintenance) or Spring's own **HTTP interfaces** (`@HttpExchange`) | — |
| Failing well when a dependency fails | **Spring Cloud Circuit Breaker** with Resilience4j | a mesh's outlier detection and retries |
| Messaging between services | **Spring Cloud Stream** (Kafka, RabbitMQ binders) | — |
| Functions on any platform | **Spring Cloud Function** | — |

Use the release train whose version matches your Spring Boot generation (the Spring Cloud
project page has the compatibility table) and import its BOM, so all Spring Cloud artifacts
agree.

## Gateway

Spring Cloud Gateway routes requests by predicates (path, host, header, method) and changes
them with filters (strip a prefix, add headers, rate-limit, retry, circuit-break):

```yaml
spring:
  cloud:
    gateway:
      server:
        webmvc:
          routes:
            - id: orders
              uri: lb://orders            # "lb://" resolves the service through discovery
              predicates:
                - Path=/api/orders/**
              filters:
                - StripPrefix=1
```

A gateway is where **gateway offloading** (TLS, token validation, rate limits) and
**Backends for Frontends** live. Keep business logic out of it: it is on every request's path
and must be the most available component you run.

## Discovery and client-side load balancing

With **server-side** load balancing, the client calls one address and a load balancer picks an
instance. With **client-side** load balancing, the client asks a registry for the instances of
`orders` and picks one itself:

```java
@Bean
@LoadBalanced                       // resolve "http://orders" through discovery on every call
RestClient.Builder loadBalanced() {
    return RestClient.builder();
}
```

Spring Cloud LoadBalancer's default is **round robin**; it can prefer instances in the same
**zone** (cheaper, faster), skip instances reported unhealthy, and keep a request on the same
instance (sticky sessions, rarely a good idea). On Kubernetes, a Service already balances
connections, so client-side balancing is mostly useful for zone awareness, for many short
calls over few long-lived connections, or outside Kubernetes.

## Externalised configuration

Spring Cloud Config Server serves properties from a Git repository, per application and
profile; clients import it with `spring.config.import=configserver:`. You get versioned,
reviewed configuration and one place to change it. Refreshing at runtime (`@RefreshScope`,
`/actuator/refresh`) is convenient but turns configuration changes into live, untested
deployments: many teams prefer to roll out configuration changes like code. Secrets belong in a
secrets manager (Vault, a cloud secrets service), not in the Git repository.

## Calling other services

Spring Framework's **HTTP interfaces** declare a client as a Java interface:

```java
@HttpExchange("/orders")
interface OrdersClient {
    @GetExchange("/{id}")
    Order get(@PathVariable long id);
}
```

Spring Boot 4 can create such clients for you (`@ImportHttpServices`) on top of `RestClient`.
They replace OpenFeign for new code: same declarative style, no extra framework, and the same
client works with the load-balanced builder above.

## Resilience: timeouts, retries, circuit breakers, fallbacks

A slow dependency is worse than a dead one: threads wait, pools fill, and the failure spreads
backwards. The patterns, in the order you should add them:

1. **Timeouts** on every remote call (connect and read). Without them, nothing else helps.
2. **Retries** only for idempotent calls, with exponential backoff and jitter, capped, and on
   **another instance** when possible.
3. A **circuit breaker** per dependency (or per instance): after a run of failures it **opens**
   and fails fast for a while without calling; then it lets a trial call through
   (**half-open**); success closes it, failure opens it again.

```text
CLOSED ──(N consecutive failures)──▶ OPEN ──(wait time elapsed)──▶ HALF_OPEN
   ▲                                   ▲                              │
   └──────────(trial succeeds)─────────┼──────────────────────────────┘
                                       └──────(trial fails)───────────┘
```

4. A **fallback**: a cached value, a default, a reduced answer, or a clear error. A fallback
   that calls another fragile service is not a fallback.
5. **Bulkheads**: separate thread pools or concurrency limits per dependency so one slow
   dependency cannot take every thread.

Spring Cloud Circuit Breaker wraps Resilience4j (`CircuitBreakerFactory.create("orders").run(call,
fallback)`); Spring Framework 7 also has `@Retryable` and `@ConcurrencyLimit` built in.

## Do you need Spring Cloud?

On Kubernetes with a service mesh, discovery, balancing, retries, mTLS and outlier detection
already exist in the platform; adding Eureka and Ribbon-era patterns duplicates them and makes
failures harder to reason about. Choose per concern: often a gateway, HTTP interfaces,
Resilience4j and configuration from the platform are enough.

## Summary

- Spring Cloud packages the recurring problems of distributed applications: gateway, discovery,
  client-side balancing, configuration, declarative clients, resilience and messaging.
- Check what your platform already provides before adding a Spring Cloud component.
- Every remote call needs a timeout; retries need idempotency and backoff; circuit breakers stop
  failures from spreading; fallbacks must be cheap and safe.
- Prefer HTTP interfaces over OpenFeign for new code.

## Further reading

- Spring Cloud project page and release trains: <https://spring.io/projects/spring-cloud>
- Spring Cloud Gateway reference: <https://docs.spring.io/spring-cloud-gateway/reference/>
- Spring Cloud Commons, "Spring Cloud LoadBalancer": <https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html>
- Spring Cloud Circuit Breaker reference: <https://docs.spring.io/spring-cloud-circuitbreaker/reference/>
- Spring Framework reference, "HTTP Interface": <https://docs.spring.io/spring-framework/reference/integration/rest-clients.html#rest-http-interface>
- Martin Fowler, "CircuitBreaker": <https://martinfowler.com/bliki/CircuitBreaker.html>

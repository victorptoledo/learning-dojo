# Cloud Design Patterns and Performance Antipatterns

Most distributed systems are assembled from a small vocabulary of recurring solutions: put a
gateway in front, hand the client a signed link instead of streaming the file through your
servers, answer `202 Accepted` and let the client poll, strangle the old system one route at a
time. Cloud providers catalogue these as **cloud design patterns**. Knowing them by name lets
you propose a design in one sentence and, as important, recognise the **antipatterns** that make
systems slow under load. This lesson is a map of the patterns you have not met yet in this
track, grouped by the problem they solve, and of the performance antipatterns to look for in a
review.

## At the edge: gateways, BFFs, sidecars and ambassadors

| Pattern | Problem | How |
| --- | --- | --- |
| **Gateway routing** | clients must know many service addresses | one entry point routes by path or header to the right service |
| **Gateway aggregation** | a screen needs five calls, a phone pays five round trips | the gateway fans out and returns one combined response |
| **Gateway offloading** | every service re-implements TLS, auth, rate limits | do them once at the gateway; services trust its headers |
| **Backends for Frontends (BFF)** | one general API fits neither the mobile app nor the web | one thin backend per client type, owned by that client's team |
| **Sidecar** | every service needs logging, proxying, certificates, in any language | run the helper as a separate process or container next to each instance |
| **Ambassador** | calls to a remote service need retries, timeouts, routing, telemetry | a sidecar that is an out-of-process client proxy for outbound calls |

A service mesh is the sidecar and ambassador patterns applied to every service at once. The
cost of all edge patterns is the same: one more hop and one more component that must be more
available than everything behind it, so keep gateways free of business logic.

## Migrating and integrating: strangler fig and anti-corruption layer

- **Strangler fig**: put a routing façade in front of the legacy system and move features one
  route at a time to the new system; when no route is left, switch the legacy system off. Each
  step is small, reversible and in production. The façade is often the gateway above.
- **Anti-corruption layer (ACL)**: when the new system must talk to the old one, translate at the
  boundary so the old model (its codes, padding, null conventions) never leaks into the new
  bounded context. The ACL is a set of adapters and translators, owned by the new side.

## Moving data: valet key, claim check and static content

- **Valet key**: clients upload or download large objects **directly** to and from storage with a
  short-lived, narrowly scoped token: one object, one permission, an expiry, often a size limit.
  Pre-signed S3 URLs and Azure SAS tokens are valet keys. Your servers stop proxying gigabytes,
  but you must keep the scope tight and the lifetime short: a valet key is a bearer token.
- **Claim check**: a message bus is bad at large payloads (size limits, cost, slow consumers).
  Store the payload in blob storage and send only a reference (the claim check); the consumer
  fetches the payload. A content hash as the key makes it idempotent and verifiable.
- **Static content hosting**: serve images, scripts and downloads from object storage behind a
  CDN, not from application servers.

## Asynchronous work: async request-reply, queues and pipelines

**Asynchronous request-reply** decouples a long operation from the HTTP request:

```text
POST /reports            → 202 Accepted, Location: /reports/jobs/42, Retry-After: 5
GET  /reports/jobs/42    → 200 {"status": "running"}         (poll, honouring Retry-After)
GET  /reports/jobs/42    → 303 See Other, Location: /reports/42   (done)
```

The client never holds a connection for minutes, and the work can be retried by a worker without
the client noticing. Related patterns:

| Pattern | Use it when |
| --- | --- |
| **Queue-based load levelling** | bursts would overload a service; the queue absorbs the peak and workers drain it at a steady rate |
| **Competing consumers** | one queue, many identical workers, each message processed by one; scale by adding workers |
| **Priority queue** | paying customers or urgent jobs must overtake bulk work (separate queues per priority is the robust form) |
| **Pipes and filters** | a job is a chain of independent steps (decode, resize, watermark, store), each scaled and retried on its own |
| **Scheduler agent supervisor / saga** | a workflow spans several services and must finish or compensate (seen in the messaging lesson) |

## Reliability patterns, by name

You have built several of these already; here are the names a design review will use:
**retry** (with backoff and jitter), **circuit breaker**, **bulkhead** (isolate resources per
dependency or tenant), **rate limiting / throttling**, **health endpoint monitoring**,
**compensating transaction**, **leader election**, **cache-aside**, **CQRS** and **materialized
view**, **sharding**, **event sourcing**. A pattern name is shorthand for a decision and its
trade-offs; say both.

## Performance antipatterns

The same handful of mistakes cause most slow systems. Each has a symptom you can see in metrics
and a standard fix.

| Antipattern | Symptom | Fix |
| --- | --- | --- |
| **Chatty I/O** | many small calls per request (N+1 queries, one HTTP call per item) | batch, join, or fetch in one round trip |
| **Extraneous fetching** | reading whole rows or objects to use one field; filtering in memory | select only what you need; filter and page in the data store |
| **Busy database** | the database CPU is high from logic (stored procedures, formatting) | move processing to the stateless tier that scales out |
| **Busy front end** | request threads do heavy CPU or I/O work | hand the work to background workers (queues, async request-reply) |
| **Synchronous I/O** | threads blocked on I/O, thread pools exhausted at low CPU | non-blocking or virtual-thread I/O, async APIs |
| **Improper instantiation** | creating clients and connection pools per request | create once and share (HTTP clients, DB pools, SDK clients) |
| **No caching** | the same expensive reads repeated | cache-aside with a TTL, CDN for static content |
| **Monolithic persistence** | one database for every kind of data and workload | separate stores per workload (transactions, search, analytics, blobs) |
| **Noisy neighbour** | one tenant degrades everyone on shared resources | per-tenant quotas, bulkheads, cells and shuffle sharding |
| **Retry storm** | retries multiply load during an outage | capped retries with jittered backoff, retry budgets, circuit breakers |

Find them with **load tests** at realistic data sizes and with tracing: one trace that shows 200
database spans for a single page is chatty I/O, whatever the average latency says.

## Choosing patterns

1. Name the problem first (large uploads through our API servers; a 3-minute report blocking a
   request), then the pattern. A pattern without a problem is accidental complexity.
2. State the cost: an extra hop, eventual consistency, a new component to operate, a token that
   can leak.
3. Prefer the managed form (pre-signed URLs, a managed API gateway, a managed queue) unless you
   have a reason to build it.

## Summary

- Edge patterns (gateway, BFF, sidecar, ambassador) centralise cross-cutting work at the cost of a
  hop that must stay simple and highly available.
- Strangler fig moves a legacy system route by route; an anti-corruption layer keeps its model
  out of the new one.
- Valet key and claim check keep large data off your servers and your bus; scope and expire
  valet keys tightly.
- Async request-reply, load levelling, competing consumers and pipes and filters turn long or
  bursty work into queued, retryable steps.
- Review designs for chatty I/O, extraneous fetching, busy tiers, synchronous I/O, improper
  instantiation, missing caches, noisy neighbours and retry storms.

## Further reading

- Azure Architecture Center, "Cloud design patterns": <https://learn.microsoft.com/en-us/azure/architecture/patterns/>
- Azure Architecture Center, "Performance antipatterns for cloud applications": <https://learn.microsoft.com/en-us/azure/architecture/antipatterns/>
- Martin Fowler, "Strangler Fig Application": <https://martinfowler.com/bliki/StranglerFigApplication.html>
- Sam Newman, "Backends For Frontends": <https://samnewman.io/patterns/architectural/bff/>
- AWS Prescriptive Guidance, "Cloud design patterns, architectures, and implementations": <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/introduction.html>

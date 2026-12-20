---
from: java
status: draft
concept: "Cloud design patterns"
from_way: "Spring Boot services that proxy uploads, run long jobs inside the request and call each other directly."
native_way: "Named patterns at the system level: gateways and BFFs at the edge, signed URLs for large data, queues for long work, and a review checklist of performance antipatterns."
sensei_tip: "The AWS SDK for Java v2 S3Presigner and the Azure BlobServiceSasSignatureValues give you a valet key in a few lines; keep the signature duration in minutes, not days."
---

| Java / Spring | Cloud pattern |
| --- | --- |
| Spring Cloud Gateway routes and filters | gateway routing and offloading |
| a separate Spring Boot app per client type | Backends for Frontends |
| `S3Presigner.presignPutObject(...)` | valet key |
| `ResponseEntity.accepted().location(...)` with a job resource | asynchronous request-reply |
| `@KafkaListener` or `@RabbitListener` with concurrency | competing consumers |
| Hibernate `JOIN FETCH` or `@BatchSize` instead of N+1 | fixing chatty I/O |
| one shared `HttpClient` or `RestClient` bean | avoiding improper instantiation |

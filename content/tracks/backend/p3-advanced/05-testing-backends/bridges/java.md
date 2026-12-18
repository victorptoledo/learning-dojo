---
from: java
status: draft
concept: "Testing a backend"
from_way: "JUnit tests with Mockito mocks for every collaborator and @SpringBootTest on an H2 database."
native_way: "A suite shaped by risk: fast unit tests with fakes, integration tests on real dependencies with Testcontainers, contracts between services, and mutation testing to judge it."
sensei_tip: "Spring Boot's @ServiceConnection on a Testcontainers container wires the datasource or Kafka properties for you; PIT runs with mvn org.pitest:pitest-maven:mutationCoverage."
---

| Java | Concept |
| --- | --- |
| `@Mock`, `when(...).thenReturn(...)` | stub or mock |
| an `InMemoryOrderRepository` | fake |
| Testcontainers `PostgreSQLContainer` | integration test with a real database |
| WireMock, `MockRestServiceServer` | stub server for HTTP dependencies |
| Pact JVM, Spring Cloud Contract | contract tests |
| PIT (pitest) | mutation testing |
| Awaitility | polling for asynchronous effects |

---
from: csharp
status: draft
concept: "Testing a backend"
from_way: "xUnit with Moq for every interface and the EF Core in-memory provider."
native_way: "Fakes for units, WebApplicationFactory with a real database in Testcontainers for integration, Pact for contracts, Stryker.NET for mutation testing."
sensei_tip: "Microsoft itself recommends against the EF Core in-memory provider for testing database behaviour; Testcontainers for .NET runs the real SQL Server or PostgreSQL."
---

| .NET | Concept |
| --- | --- |
| Moq, NSubstitute | stubs and mocks |
| a hand-written in-memory repository | fake |
| `WebApplicationFactory<T>` with Testcontainers | integration test |
| WireMock.Net | stub HTTP dependencies |
| PactNet | contract tests |
| Stryker.NET | mutation testing |
| FsCheck | property-based testing |

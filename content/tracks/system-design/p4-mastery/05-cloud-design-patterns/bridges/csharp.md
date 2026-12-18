---
from: csharp
status: draft
concept: "Cloud design patterns"
from_way: "ASP.NET Core services that stream files through controllers and do long work inside requests."
native_way: "Named patterns at the system level: YARP or a managed gateway, SAS tokens, background workers behind 202 responses, and the performance antipatterns catalogue."
sensei_tip: "Azure's own pattern and antipattern catalogues are written with .NET samples; BlobSasBuilder with a short ExpiresOn and only the needed permissions is the valet key."
---

| C# / .NET | Cloud pattern |
| --- | --- |
| YARP reverse proxy | gateway routing and offloading |
| `BlobSasBuilder` / `GenerateSasUri` | valet key |
| `Results.Accepted(location)` and a `BackgroundService` | asynchronous request-reply |
| Azure Service Bus processors with `MaxConcurrentCalls` | competing consumers |
| EF Core `Include` / split queries instead of N+1 | fixing chatty I/O |
| `IHttpClientFactory` instead of `new HttpClient()` per call | avoiding improper instantiation |

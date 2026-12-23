---
from: csharp
status: draft
concept: "Ask questions of a running system"
from_way: "You attach Visual Studio or open the Windows Event Viewer on the server."
native_way: "The service exports metrics, logs and traces, and you query them from one place."
sensei_tip: ".NET has the OpenTelemetry shapes built in: Activity is a span, Meter makes metrics and ILogger makes structured logs."
---

| C# world | Observability |
| --- | --- |
| Activity | span |
| Meter and Counter<T> | metrics |
| ILogger scopes | log context |
| dotnet-trace | profile |

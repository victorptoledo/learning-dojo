---
from: csharp
status: draft
concept: "Finding out where the time goes"
from_way: "dotnet-trace, Application Insights and a TaskCanceledException."
native_way: "The same idea outside the process: split the time by layer and look at the packets."
sensei_tip: "HttpClient's timeout appears as TaskCanceledException: check the inner TimeoutException before you blame a cancelled request."
---

| C# | On the network |
| --- | --- |
| `dotnet-counters monitor System.Net.Http` | connections and queues |
| `SocketsHttpHandler` activities | `curl -w` |
| `git bisect` | dividing the path in half |
| `pktmon` on Windows | `tcpdump` |

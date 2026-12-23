---
from: csharp
status: draft
concept: "Measure what users feel"
from_way: "You open Performance Monitor and look at processor time and private bytes."
native_way: "ASP.NET Core already emits http.server.request.duration: rate, errors and duration in one histogram."
sensei_tip: "Thread pool queue length is the number people forget. It is the saturation behind many async-over-sync slowdowns."
---

| C# world | Choosing measurements |
| --- | --- |
| Performance Monitor | USE, for causes |
| http.server.request.duration | RED in one metric |
| thread pool queue length | saturation |
| average request time | p50 and p99 |

---
from: csharp
status: draft
concept: "Log events with fields"
from_way: "_logger.LogInformation($\"Paid {amount} for {order}\")."
native_way: "A message template keeps the names: LogInformation(\"Paid {Amount} for {OrderId}\", amount, order)."
sensei_tip: "That $ is the whole difference. With it you send text; without it, ILogger sends the template and the named values."
---

| C# world | Structured logging |
| --- | --- |
| $"interpolation" | message template |
| BeginScope | request context |
| Serilog | JSON sink and enrichers |
| EventId | a stable name for the event |

---
from: csharp
status: draft
concept: "A pipeline between apps and backends"
from_way: "Serilog sinks and enrichers set up in each service."
native_way: "Enrich and route in the Collector; the service only knows AddOtlpExporter()."
sensei_tip: "The ASP.NET Core pipeline is a good model: middlewares in order, any of them can end the request."
---

| C# world | The Collector |
| --- | --- |
| Serilog sink | exporter |
| Serilog enricher | processor |
| middleware order | processor order |
| Channel<T> bounded | sending_queue |

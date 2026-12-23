---
from: csharp
status: draft
concept: "Spend telemetry on answers"
from_way: "appsettings.json with Default: Information for all libraries."
native_way: "Set levels per category, and use views to drop tags or instruments before they are exported."
sensei_tip: "AddView(name, MetricStreamConfiguration.Drop) removes an instrument, and TagKeys keeps only the tags you list, adding up the rest. Here removing a tag is safe."
---

| C# world | Telemetry cost |
| --- | --- |
| LogLevel per category | volume at the source |
| AddView with TagKeys | aggregate a label away |
| daily cap | a limit, and blindness when it is hit |
| ILogger.IsEnabled | skip work |

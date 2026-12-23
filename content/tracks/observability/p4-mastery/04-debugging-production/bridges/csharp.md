---
from: csharp
status: draft
concept: "Debug with evidence"
from_way: "You open a memory dump in Visual Studio."
native_way: "Start with statistics, end with a dump: first which requests, then which code."
sensei_tip: "Group by in KQL or SQL over wide events does most of this work. Learn it before you learn WinDbg."
---

| C# world | Debugging production |
| --- | --- |
| dump analysis | last step, for one process |
| KQL summarize by | shares per attribute |
| deployment slot swap | mitigation |
| IntelliTrace | trace |

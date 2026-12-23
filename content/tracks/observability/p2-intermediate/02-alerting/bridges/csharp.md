---
from: csharp
status: draft
concept: "Rules and routing for alerts"
from_way: "Application Insights sends an e-mail when a metric crosses a line."
native_way: "The rules are YAML in the repository, reviewed and tested as code."
sensei_tip: "Test rules with promtool and routes with amtool in CI. An alert that was never tested is a guess."
---

| C# world | Alerting |
| --- | --- |
| alert set up in a portal | rule in Git |
| action group | receiver |
| severity 0 to 4 | page or ticket |
| maintenance window | silence or time interval |

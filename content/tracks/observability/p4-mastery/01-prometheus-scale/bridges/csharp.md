---
from: csharp
status: draft
concept: "Grow a metrics system"
from_way: "SQL Server with an Always On replica and an archive database."
native_way: "Independent replicas, deduplicated when read, and object storage for history."
sensei_tip: "There is no failover to configure. Both replicas are always active, so losing one is a non-event."
---

| C# world | Prometheus at scale |
| --- | --- |
| Always On replica | second Prometheus |
| partition switching | blocks and retention |
| archive database | object storage |
| resource governor | limits per tenant |

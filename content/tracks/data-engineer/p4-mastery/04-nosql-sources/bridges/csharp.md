---
from: csharp
status: draft
concept: "NoSQL for data engineers"
from_way: "Entity Framework on SQL Server for everything."
native_way: "Cosmos DB, MongoDB or Redis where they fit, with the analytics path through change feeds or exports."
sensei_tip: "Cosmos DB's change feed and Synapse Link (analytical store) exist so analytics do not consume request units of the transactional container."
---

| .NET | Data engineering view |
| --- | --- |
| EF Core | relational, normalised |
| Cosmos DB SDK | documents, partition keys, change feed |
| StackExchange.Redis | cache, not a source of truth |
| MongoDB .NET driver | change streams |

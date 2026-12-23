---
from: csharp
status: draft
concept: "Learning routes from others"
from_way: "Service discovery in .NET Aspire or Consul: names resolve to live instances."
native_way: "Routers announce what they reach, withdraw it when it fails, and each one decides by itself."
sensei_tip: "Think of BGP's best path as OrderByDescending(localPref).ThenBy(pathLength)…, with MED as the one step that does not fit."
---

| C# | On the network |
| --- | --- |
| `OrderBy(…).ThenBy(…)` | the steps of the best path |
| `PriorityQueue<TElement, TPriority>` | the heart of OSPF's SPF |
| a signed NuGet package | a ROA: proof of the origin |
| a health probe that fails | a route withdrawn |

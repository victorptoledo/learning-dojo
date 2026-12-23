---
from: csharp
status: draft
concept: "Running a network like software"
from_way: "Tests, a pull request, a pipeline, and a slot swap that can be undone."
native_way: "The same discipline for routes and rules: checks before, small steps, and a way back that does not need the network."
sensei_tip: "An Azure deployment slot is the right mental model for a pair of firewalls: prepare the idle one, move the traffic, keep the old one ready."
---

| C# | On the network |
| --- | --- |
| `az deployment what-if` | what will change in the network |
| slot swap | move the traffic, keep the way back |
| health checks in ASP.NET | a probe: what the user sees |
| `Meter` against `Activity` | counters against flow records |

---
from: csharp
status: draft
concept: "See which code burns the CPU"
from_way: "The Visual Studio profiler on your own machine."
native_way: "dotnet-trace in a container, or an agent that samples all the time."
sensei_tip: "Your laptop has other data and other hardware. Profile production, where the regular expression meets the 4 MB invoice."
---

| C# world | Profiling |
| --- | --- |
| Visual Studio profiler | CPU profile |
| dotnet-trace, speedscope | flame graph |
| dotnet-gcdump | heap profile |
| PerfView thread time | off-CPU |

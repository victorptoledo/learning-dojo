---
from: csharp
status: draft
concept: "Architecture styles"
from_way: "N-tier ASP.NET with Web Forms code-behind."
native_way: "MVVM with bindings for desktop and mobile, MVC or minimal APIs on the server, plug-ins and pipelines where needed."
sensei_tip: "MVVM was born in WPF: INotifyPropertyChanged, ICommand and the CommunityToolkit.Mvvm source generators are the reference implementation of the pattern."
---

| Style | .NET example |
| --- | --- |
| MVVM | WPF, .NET MAUI, CommunityToolkit.Mvvm |
| MVC | ASP.NET Core MVC |
| microkernel | MEF, `AssemblyLoadContext` plug-ins |
| pipeline | ASP.NET Core middleware, TPL Dataflow |
| reactive | Rx.NET, Orleans actors |

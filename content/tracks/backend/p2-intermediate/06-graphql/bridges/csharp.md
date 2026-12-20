---
from: csharp
status: draft
concept: "GraphQL resolvers in .NET"
from_way: "ASP.NET Core controllers and OData for flexible queries."
native_way: "Hot Chocolate types and resolvers, with batch DataLoaders and projections to EF Core."
sensei_tip: "Hot Chocolate's [UseProjection] turns the selection into an EF Core Select, and its DataLoaders batch the rest; limit cost with its built-in operation complexity analyzer."
---

| ASP.NET Core | Hot Chocolate |
| --- | --- |
| controller action | resolver method |
| `$select` in OData | the GraphQL selection |
| filters | `[UseFiltering]`, `[UsePaging]` |

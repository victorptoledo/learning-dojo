---
from: csharp
status: draft
concept: "database/sql, varargs and builds"
from_way: "ADO.NET or Dapper with a pooled connection, params arrays, optional parameters and the options pattern, conditional compilation."
native_way: "database/sql with a pool, scanning into variables, ...T, functional options, and //go:build instead of #if."
sensei_tip: "params int[] is ...int; DBNull becomes sql.Null*; #if DEBUG maps to a //go:build tag on a whole file, because Go has no conditional compilation inside a file."
---

| C# | Go |
| --- | --- |
| `DbConnection` pooling | `*sql.DB` |
| `DBNull.Value` | `sql.NullString` |
| `params int[] xs` | `xs ...int` |
| optional parameters, `IOptions<T>` | functional options or config struct |
| `#if DEBUG` | `//go:build debug` file |
| assembly version | `-ldflags -X`, `debug.ReadBuildInfo` |

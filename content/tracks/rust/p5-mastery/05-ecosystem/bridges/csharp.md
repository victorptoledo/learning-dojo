---
from: csharp
status: draft
concept: "The Rust ecosystem"
from_way: "NuGet, System.Text.Json, System.CommandLine, HttpClient and ASP.NET Core, EF Core or Dapper, FsCheck."
native_way: "crates.io, serde, clap, reqwest and axum, Diesel or sqlx, proptest."
sensei_tip: "sqlx is closest to Dapper (plain SQL mapped to types), with the bonus that query! checks the SQL against the database at compile time."
---

| .NET | Rust |
| --- | --- |
| NuGet | crates.io |
| System.Text.Json attributes | serde attributes |
| System.CommandLine | clap |
| HttpClient, minimal APIs | reqwest, axum |
| Dapper, EF Core | sqlx, Diesel |
| FsCheck | proptest |
| XML doc comments | rustdoc |

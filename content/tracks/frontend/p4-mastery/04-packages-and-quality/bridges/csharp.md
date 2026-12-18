---
from: csharp
status: draft
concept: "Packages and code quality"
from_way: "NuGet with exact versions, packages.lock.json opt-in, Roslyn analyzers and dotnet format."
native_way: "npm with caret ranges and a lockfile always, ESLint and Prettier."
sensei_tip: "RestorePackagesWithLockFile plus --locked-mode is NuGet's npm ci; Roslyn analyzers play ESLint's role and dotnet format plays Prettier's."
---

| .NET | Frontend |
| --- | --- |
| `.csproj` `PackageReference` | `package.json` |
| `packages.lock.json` | `package-lock.json` |
| `dotnet restore --locked-mode` | `npm ci` |
| Roslyn analyzers | ESLint |
| `dotnet format` | Prettier |

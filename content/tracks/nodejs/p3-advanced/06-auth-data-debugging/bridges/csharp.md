---
from: csharp
status: draft
concept: "Auth, data and debugging"
from_way: "ADO.NET or EF Core with parameters, ASP.NET Core Identity and cookie authentication, the Visual Studio debugger."
native_way: "Drivers and ORMs such as Prisma or Drizzle, crypto.scrypt with a session store, and the V8 inspector in VS Code."
sensei_tip: "ASP.NET Core Identity's PasswordHasher stores the algorithm and iteration count with the hash so it can upgrade them; store scrypt parameters the same way."
---

| .NET | Node.js |
| --- | --- |
| EF Core migrations | Prisma, Drizzle, Knex migrations |
| `SqlParameter` | `?`, `$1` placeholders |
| `PasswordHasher<T>` | `scrypt$N$r$p$salt$hash` |
| cookie authentication | session table + cookie |
| attach to process | `--inspect`, VS Code attach |

---
from: csharp
status: draft
concept: "Authorization models"
from_way: "[Authorize(Roles = \"Admin\")] attributes on controllers."
native_way: "Policies and resource-based authorization that combine roles, attributes and relations."
sensei_tip: "ASP.NET Core's IAuthorizationService.AuthorizeAsync(user, resource, requirement) is resource-based authorization: the handler sees the object, which is where tenant and relation checks belong."
---

| .NET | Authorization concept |
| --- | --- |
| `[Authorize(Roles = ...)]` | RBAC |
| policies with requirements and handlers | ABAC |
| resource-based `AuthorizeAsync` | per-object checks |
| OpenFGA .NET SDK | ReBAC |
| separate response DTOs | property-level authorization and masking |

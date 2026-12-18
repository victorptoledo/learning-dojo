---
from: java
status: draft
concept: "Authorization models"
from_way: "if (user.hasRole(\"ADMIN\")) checks scattered through Spring controllers."
native_way: "A model per need: roles for coarse rights, attribute rules for tenants and classifications, relations for sharing, decided by one component the API asks."
sensei_tip: "Spring Security's AuthorizationManager and @PreAuthorize(\"@docs.canRead(#id, authentication)\") delegate to a bean, which can call OpenFGA's Java SDK for ReBAC checks."
---

| Java / Spring | Authorization concept |
| --- | --- |
| `hasRole`, `RoleHierarchy` | RBAC with inheritance |
| `@PreAuthorize` with a bean method | a policy decision point |
| OpenFGA or SpiceDB Java clients | ReBAC checks |
| Cedar Java, OPA over HTTP | ABAC policies |
| Jackson `@JsonView` or separate DTOs | property-level authorization and masking |

---
from: go
status: draft
concept: "Authorization models"
from_way: "Middleware that reads a role claim from the JWT."
native_way: "An authorizer interface the handlers call with subject, action and object, backed by roles, attribute policies or a relation store."
sensei_tip: "OPA and SpiceDB are written in Go and embed well: OPA's rego package evaluates policies in-process, and the authzed-go client talks to SpiceDB."
---

| Go | Authorization concept |
| --- | --- |
| role middleware | RBAC at the edge |
| `github.com/open-policy-agent/opa/rego` | ABAC policies in process |
| authzed-go (SpiceDB), openfga go-sdk | ReBAC |
| `Can(ctx, subject, action, object)` interface | policy decision point |
| separate response structs | property-level authorization and masking |

---
from: python
status: draft
concept: "Authorization models"
from_way: "Django permissions and groups, or decorators that check a role."
native_way: "Roles, attribute rules and relation tuples decided by a policy component, with object, property and list checks in the API."
sensei_tip: "django-guardian adds per-object permissions to Django; for larger systems the openfga-sdk Python client and OPA's REST API keep policy out of views."
---

| Python | Authorization concept |
| --- | --- |
| Django groups and permissions | RBAC |
| django-guardian object permissions | per-object rights |
| openfga-sdk | ReBAC |
| OPA (Rego) via HTTP, cedarpy | ABAC policies |
| Pydantic response models per audience | property-level authorization and masking |

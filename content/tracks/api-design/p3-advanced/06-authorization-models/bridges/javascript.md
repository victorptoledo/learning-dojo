---
from: javascript
status: draft
concept: "Authorization models"
from_way: "Express middleware that checks req.user.role."
native_way: "A decision component that combines roles, attributes and relations, called for objects, properties and lists."
sensei_tip: "CASL expresses RBAC and ABAC rules in JavaScript and can turn them into database filters for list endpoints; @openfga/sdk handles ReBAC."
---

| Node.js | Authorization concept |
| --- | --- |
| role middleware | RBAC at the edge |
| CASL abilities with conditions | ABAC |
| `@openfga/sdk` | ReBAC |
| CASL `accessibleBy` / Prisma filters | filtering list endpoints |
| zod schemas per audience | property-level authorization and masking |

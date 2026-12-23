---
from: javascript
status: draft
concept: "Learning routes from others"
from_way: "DNS or a registry tells your service where the others are."
native_way: "Routers announce what they reach, withdraw it when it fails, and each one decides by itself."
sensei_tip: "npm resolves the nearest node_modules first: 'most specific wins' is the same rule that makes a hijacked /25 beat your /24."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `routes.sort((a, b) => …)` | the steps of the best path |
| a pub/sub channel of changes | announcements and withdrawals |
| health check removes an instance | a route withdrawn |
| a dependency confusion attack | a BGP hijack: a name believed without proof |

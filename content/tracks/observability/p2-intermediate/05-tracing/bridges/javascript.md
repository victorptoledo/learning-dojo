---
from: javascript
status: draft
concept: "Follow one request across services"
from_way: "You add an x-request-id header in middleware and forward it by hand."
native_way: "The Node.js SDK instruments http, express and database clients, with AsyncLocalStorage under it."
sensei_tip: "Load the SDK before any other module (--import). Modules imported earlier are not patched, and nothing warns you."
---

| JavaScript world | Tracing |
| --- | --- |
| x-request-id | traceparent |
| console.time | span |
| AsyncLocalStorage | current context |
| Promise.all in a waterfall | children in parallel |

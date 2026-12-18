---
from: javascript
status: draft
concept: "NoSQL for data engineers"
from_way: "Mongoose models in the app, and analytics by querying the same database."
native_way: "Analytics from extracted data in a warehouse, fed by change streams, never by heavy queries on the app's database."
sensei_tip: "A Mongoose schema only constrains documents written through Mongoose; other writers and older documents can still have any shape, so analytics must expect drift."
---

| Node.js | Data engineering view |
| --- | --- |
| Mongoose schemas | an app-level contract, not a database one |
| MongoDB `watch()` | change streams |
| DynamoDB DocumentClient | single-table design |
| Redis | cache and counters |

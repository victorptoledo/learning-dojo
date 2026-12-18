---
from: javascript
status: draft
concept: "GraphQL resolvers in Node.js"
from_way: "Express routes and fetch calls from the frontend for each resource."
native_way: "Apollo Server or GraphQL Yoga resolvers, with the dataloader package per request."
sensei_tip: "dataloader collects keys within one event-loop tick: `new DataLoader(ids => db.authors.findMany({ where: { id: { in: ids } } }))`, returning results in the order of the keys."
---

| Express | GraphQL server |
| --- | --- |
| `app.get('/books/:id')` | `Query.book` resolver |
| response shaping in the route | the client's query |
| middleware auth | auth in context and resolvers |

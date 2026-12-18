---
from: go
status: draft
concept: "GraphQL resolvers in Go"
from_way: "net/http handlers returning JSON."
native_way: "gqlgen: schema-first, generated resolver interfaces, and dataloaden or graph-gophers/dataloader for batching."
sensei_tip: "gqlgen generates a resolver method per field you mark; put a loader in the request context in a middleware so each request batches and caches on its own."
---

| net/http | gqlgen |
| --- | --- |
| a handler per path | a resolver per field |
| struct tags for JSON | the schema |
| N calls in a loop | one loader batch |

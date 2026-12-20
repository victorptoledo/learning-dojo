---
from: python
status: draft
concept: "GraphQL resolvers in Python"
from_way: "Flask or FastAPI routes returning dicts."
native_way: "Strawberry or Graphene types with resolvers, and a DataLoader per request."
sensei_tip: "Strawberry's DataLoader batches async loads per request; create it in the context, never as a global, or one user's cache leaks into another's."
---

| Python | GraphQL |
| --- | --- |
| a FastAPI route | a resolver |
| Pydantic model | a GraphQL type |
| `asyncio.gather` of N queries | one DataLoader batch |

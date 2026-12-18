---
from: java
status: draft
concept: "GraphQL resolvers in Java"
from_way: "Spring MVC @RestController methods, one per URL, returning DTOs."
native_way: "Spring for GraphQL @Controller methods, one per schema field, with @BatchMapping for nested lists."
sensei_tip: "Start schema-first in src/main/resources/graphql, map root fields with @QueryMapping and every nested object field with @BatchMapping; test with GraphQlTester and assert the number of SQL statements."
---

| Spring MVC | Spring for GraphQL |
| --- | --- |
| `@GetMapping("/books/{id}")` | `@QueryMapping Book book(@Argument String id)` |
| a DTO per endpoint | the client's selection |
| `@ControllerAdvice` | `DataFetcherExceptionResolver` |

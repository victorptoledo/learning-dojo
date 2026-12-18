# GraphQL on the Server

REST gives each resource a URL and the server decides the shape of the response. **GraphQL**
gives the API one endpoint and a typed **schema**, and the client sends a query that says
exactly which fields it wants. Facebook built it for mobile apps that needed different
slices of the same data; today it sits in front of many backends, often as a
backend-for-frontend. This lesson covers what the server has to do to run it well.

## Schema, queries and mutations

```graphql
type Query {
  books(first: Int = 10, after: String): BookConnection!
  book(id: ID!): Book
}
type Mutation {
  addReview(input: AddReviewInput!): AddReviewPayload!
}
type Book { id: ID!  title: String!  author: Author  reviews: [Review!]! }
type Author { id: ID!  name: String!  books: [Book!]! }
input AddReviewInput { bookId: ID!  stars: Int!  text: String }
```

- **Types** have fields; `!` means non-null; `[Book!]!` is a non-null list of non-null books.
- **Query** is the entry point for reads, **Mutation** for writes (run in order),
  **Subscription** for pushed events (usually over WebSockets).
- **Input types** carry arguments; enums, interfaces and unions model variants.
- The schema is the contract: **schema-first** (write the SDL, generate or bind code) or
  **code-first** (annotations or builders generate the SDL).

A query asks for a tree of fields, with arguments, aliases and fragments:

```graphql
query BookPage($id: ID!) {
  book(id: $id) {
    title
    author { name }
    top: reviews(first: 3) { stars text }
  }
}
```

The response mirrors it: `{"data": {"book": {"title": ..., "author": {...}, "top": [...]}}}`.

## Validation, then execution

A server **parses** the query, **validates** it against the schema (fields exist, arguments
are known and of the right type, required ones present, scalars have no selection, objects
have one) and only then **executes** it. An invalid query returns `errors` and no `data`.

Execution calls a **resolver** for every field: a function from the parent object and the
arguments to the value. Scalar fields usually resolve to a property of the parent; object
fields fetch something. Resolvers for sibling fields can run concurrently.

## Errors and nulls

GraphQL usually answers **200 OK** even when something failed; failures are in `errors`,
each with a `message`, a `path` to the field and optional `extensions` (a code such as
`NOT_FOUND`). A field that fails becomes `null`, and if the field is non-null the null
**propagates** to the nearest nullable parent. Make fields nullable where partial results are
useful, and model expected business failures as data (a `AddReviewPayload` with `errors`)
instead of top-level errors.

## The N+1 problem and DataLoader

The query `books(first: 50) { author { name } }` calls the `author` resolver 50 times; if each
call queries the database, that is 1 + 50 queries. The fix is **batching**: resolvers ask a
**DataLoader** for author 7, the loader collects all the keys requested in the same tick and
calls one batch function (`SELECT ... WHERE id IN (...)`), then caches the results for the
request. One query per level, whatever the number of rows. Every serious server (graphql-java,
Spring for GraphQL's `@BatchMapping`, Apollo, Hot Chocolate, gqlgen) has it, and forgetting it
is the most common GraphQL performance bug.

## Protecting the server

A client can write any query, including a very expensive one: `author { books { author {
books { ... } } } }`. Defences:

- **Depth limits** and **complexity** (cost) analysis that reject a query before execution.
- **Pagination** on every list (`first` with a maximum, cursor-based connections).
- **Persisted queries**: the client sends a hash of a query registered at build time; the
  server can refuse anything else in production.
- **Timeouts** and **rate limits** by cost, not by request.
- Turn off **introspection** in production if the schema is private, and authorise in the
  resolvers or the domain layer (field-level authorisation), never only at the endpoint.

## Caching and HTTP

All queries go to one `POST /graphql`, so HTTP caches see nothing. Options: `GET` with
persisted queries for CDN caching, response caching keyed by query and variables, and client
caches normalised by type and `id` (Apollo, Relay), which is why every object should expose a
stable `id`.

## In Java: Spring for GraphQL

Spring for GraphQL runs on graphql-java. The schema lives in `src/main/resources/graphql/`,
controllers map fields:

```java
@Controller
class BookController {
    @QueryMapping
    Book book(@Argument String id) { return books.find(id); }

    @BatchMapping
    Map<Book, Author> author(List<Book> books) { return authors.byBooks(books); }
}
```

`@SchemaMapping` maps one field of one type, `@BatchMapping` batches it, and
`GraphQlTester` tests queries end to end.

## When to choose GraphQL

Good fits: many clients needing different shapes of the same graph, aggregating several
services behind one API (federation), fast-moving frontends. Poor fits: simple CRUD, file
transfer, public APIs that need HTTP caching, and teams not ready to handle query cost and
N+1. REST and GraphQL often coexist.

## Summary

- A typed schema, queries that pick their fields, one endpoint.
- Parse, validate, execute; resolvers per field.
- Errors carry a path; nulls propagate to the nearest nullable parent.
- Batch with DataLoader to avoid N+1.
- Limit depth and cost, paginate, persist queries, authorise in resolvers.

## Further reading

- GraphQL specification: <https://spec.graphql.org/>
- graphql.org, "Learn" and "Best Practices": <https://graphql.org/learn/>
- graphql/dataloader README: <https://github.com/graphql/dataloader>
- Spring for GraphQL reference: <https://docs.spring.io/spring-graphql/reference/>
- OWASP GraphQL Cheat Sheet: <https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html>

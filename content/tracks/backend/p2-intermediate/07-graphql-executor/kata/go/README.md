# GraphQL Executor (Go)

A GraphQL server does two things with every query: it **validates** it against the schema, and
it **executes** it by calling a resolver for each field. Libraries such as gqlgen do both for
you; here you write them, small enough to see why validation happens first, why depth limits
exist, and how batching turns the famous N+1 problem into one query per level.

The query arrives already parsed as a list of `Field`s (a name, its arguments, its selection
and an optional alias). `F("books", F("title")).With("first", 2)` is
`{ books(first: 2) { title } }`, and `.As("top")` gives it an alias. Write
`NewExecutor(store, maxDepth).Execute(query)`, which gives a `Result` with `Data` and `Errors`,
for this schema:

```graphql
type Query {
  books(first: Int = 10): [Book!]   # first from 1 to 50
  book(id: ID!): Book
  author(id: ID!): Author
}
type Book   { id: ID!  title: String!  year: Int!  author: Author }
type Author { id: ID!  name: String!  country: String  books: [Book!]! }
```

`Store` is the database, and each call of a method is one round trip. `InMemoryStore`
implements it and records its calls.

## Validation

Before touching the store, walk the query depth-first and collect every problem, each as a
`GraphQLError` with a message and a path: the response keys from the root to the field. If
there is any, return `nil` as the data with all of them, in walk order:

| Problem | Message |
| --- | --- |
| a field the type does not have | `Cannot query field "age" on type "Author".` |
| an argument the field does not take | `Unknown argument "limit" on field "Query.books".` |
| a missing required argument (`id`) | `Field "book" argument "id" is required.` |
| an object field with no selection | `Field "author" of type "Author" must have a selection of subfields.` |
| a scalar field with a selection | `Field "title" must not have a selection since type "String" has no subfields.` |
| the query deeper than the maximum depth (each field is one level; reported last, with an empty path) | `Query depth 4 exceeds the maximum of 3.` |

Don't validate inside a field that does not exist.

## Execution

Root fields run in order, and every object becomes an `Object` whose keys are the response keys
in selection order (a Go map has no order, so `Object` is a list of entries; it is given, and
it becomes a normal object in JSON).

- `books`: `first` defaults to 10. Outside 1 to 50 it is a **field error**: the key is `nil`,
  the error `Argument "first" must be between 1 and 50.` (path: its response key) is added, the
  store is not called, and the other root fields still run.
- `book` and `author`: one call for that id; an unknown id gives `nil`. An id that is not a
  number finds nothing, without a call.
- `id` is returned as a string, `year` as a number, and a missing `country` as `nil`.
- The `author` of a book is `nil` when the author does not exist (no error); the `books` of an
  author is an empty list for an author with no books.
- **Batching**: for `author` under a list of books, collect the author ids of all of them and
  call `AuthorsByIDs` **once**; the same for `books` under a list of authors with
  `BooksByAuthorIDs`. So a query costs one call per level, whatever the number of rows. With no
  ids to load, make no call.

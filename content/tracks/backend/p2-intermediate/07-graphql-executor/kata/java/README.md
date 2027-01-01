# GraphQL Executor

A GraphQL server does two things with every query: it **validates** it against the schema,
and it **executes** it by calling a resolver for each field. Libraries such as Spring for
GraphQL and graphql-java do both for you; here you write them, small enough to see why
validation happens first, why depth limits exist, and how batching turns the famous N+1
problem into one query per level.

The query arrives already parsed as a list of `Field`s (`alias`, `name`, `args`,
`selection`); `Field.of("books", Map.of("first", 2), Field.of("title"))` is
`{ books(first: 2) { title } }`, and `.as("top")` gives it an alias. Write
`Executor.execute(query)`, returning a `Result(data, errors)`, for this schema:

```graphql
type Query {
  books(first: Int = 10): [Book!]   # first from 1 to 50
  book(id: ID!): Book
  author(id: ID!): Author
}
type Book   { id: ID!  title: String!  year: Int!  author: Author }
type Author { id: ID!  name: String!  country: String  books: [Book!]! }
```

`Store` (implemented by `InMemoryStore`, which records its calls) is the database; each
method call is one round trip.

**Validation.** Before touching the store, walk the query depth-first and collect every
problem, each as a `GraphQLError(message, path)` where the path is the response keys from the
root to the field. If there is any, return `data = null` with all of them, in walk order:

| Problem | Message |
| --- | --- |
| a field the type does not have | `Cannot query field "age" on type "Author".` |
| an argument the field does not take | `Unknown argument "limit" on field "Query.books".` |
| a missing required argument (`id`) | `Field "book" argument "id" is required.` |
| an object field with no selection | `Field "author" of type "Author" must have a selection of subfields.` |
| a scalar field with a selection | `Field "title" must not have a selection since type "String" has no subfields.` |
| the query deeper than `maxDepth` (each field is one level; reported last, with an empty path) | `Query depth 4 exceeds the maximum of 3.` |

Don't validate inside a field that does not exist.

**Execution.** Root fields run in order, and every object becomes a map whose keys are the
response keys in selection order (`LinkedHashMap`).

- `books`: `first` defaults to 10. Outside 1 to 50 it is a **field error**: the key is `null`,
  the error `Argument "first" must be between 1 and 50.` (path: its response key) is added,
  the store is not called, and the other root fields still run.
- `book` and `author`: one `booksByIds` or `authorsByIds` call with the id; an unknown id
  gives `null`. An id that is not a number finds nothing, without a call.
- `id` is returned as a `String`, `year` as an `Integer`, a missing `country` as `null`.
- `Book.author` is `null` when the author does not exist (no error); `Author.books` is an
  empty list for an author with no books.
- **Batching**: for `author` under a list of books, collect the author ids of all of them and
  call `authorsByIds` **once**; the same for `books` under a list of authors with
  `booksByAuthorIds`. So a query costs one call per level, whatever the number of rows. With
  no ids to load, make no call.

There are 21 tests: 1 in `src/test/java/dojo/ExecutorTest.java` and 20 hidden ones. Run them
with `mvn test`.

# The Query Reader

Practice for *GraphQL Executor*. That kata got a query that was already parsed. Now you write the part before it. `QueryReader.read(String text)` turns this:

```graphql
{ me: user(id: 5) { name, friends(first: 2, sort: "name") { name } } }
```

into a list of `Field(alias, name, arguments, fields)`. Here it is one field with the alias `me`, the name `user`, the arguments `{id=5}` and two inner fields. Without an alias, the alias is the name.

- A **name** begins with a letter or `_`, and then come letters, digits and `_`.
- A **value** is a whole number (`-5`, as a `Long`), a text in quotes (as a `String`), `true` or `false` (as a `Boolean`), or `null`. In a text, `\"`, `\\` and `\n` are special. A line break inside of the quotes is a mistake.
- Between the pieces there can be spaces, line breaks and **commas**: GraphQL treats them all the same. Everything from `#` to the end of the line is a comment.
- `{ }` with nothing inside and `( )` with nothing inside are mistakes. An argument that is there twice is a mistake, too.
- The arguments keep their order.

A mistake throws a `QueryError` with the message `line 2: expected a name but got )`. The line is counted from 1. The end of the text is called `the end`. The tests look only at the exception and at the line, so the words behind it are up to you.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

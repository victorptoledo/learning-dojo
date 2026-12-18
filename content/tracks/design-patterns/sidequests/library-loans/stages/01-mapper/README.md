A driver hands you rows of text. Write the code that turns them into objects, so that the rest of
the library never sees a column name. `Database` is a fake: `select(table, column, values)` is one
query (`WHERE column IN (values)`), counted in `queries` and logged in `log`. An empty list of
values is a syntax error, as in SQL.

**`Mappers`** (data mappers, static):

| Method | Columns |
| --- | --- |
| `book(row)` and `row(book)` | `isbn`, `title`, `available` (a whole number, not negative) |
| `member(row, loans)` | `id`, `name`, `category` (`STUDENT`, `ADULT` or `SENIOR`, exactly) |
| `loan(row)` | `id`, `isbn`, `member`, `due` (ISO date), `returned` (`true` or `false`) |

A row that does not map is an `IllegalStateException` that names the table and the column:
`bad row in books: no title`, `bad row in books: available is 'two'`.

**`Session(db)`** (an identity map): within one session, each row becomes one object, and the same
instance comes back every time.

- `book(isbn)` and `member(id)` return an `Optional`.
- `books(isbns)` and `members(ids)` return what exists, in the order asked, without repeats. They
  load everything the session does not hold yet in one query, and query nothing when it holds
  them all.
- Members are built with a loans supplier that throws for now: loans are the next stage.

> [!NOTE]
> JPA's persistence context is an identity map: change a `Book` you "only read" and the change is
> visible to everyone in the session, and flushed at commit.

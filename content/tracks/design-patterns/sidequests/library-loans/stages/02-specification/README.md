Write the sealed interface `LoanSpec`: a rule about loans, as data. Its records are
`Overdue(LocalDate today)`, `ByMember(String member)`, `ForBook(String isbn)`, `And(left,
right)`, `Or(left, right)` and `Not(inner)`, plus `Sql(String where, List<Object> params)`.

| Member | Does |
| --- | --- |
| `overdue(today)`, `byMember(m)`, `forBook(isbn)` | static factories |
| `and(other)`, `or(other)`, `not()` | combine (default methods) |
| `test(loan)` | the rule in memory: overdue is not returned and due **before** today; the others compare the field |
| `filter(loans)` | the loans that pass, in order |
| `toSql()` | the same rule as a `WHERE` clause with `?` placeholders and the values in order |

**SQL:** `Overdue` is `returned = false AND due < ?` (value `today`), `ByMember` is `member = ?`,
`ForBook` is `isbn = ?`; `And` and `Or` wrap each side in parentheses, `(a) AND (b)`; `Not` is
`NOT (a)`. Values only ever go into `params`, never into the text.

> [!TIP]
> A `switch` over a sealed interface with record patterns is a Visitor without the
> boilerplate, and the compiler tells you when a new rule is not handled everywhere.

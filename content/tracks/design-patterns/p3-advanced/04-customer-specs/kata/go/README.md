# Customer Specs (Go)

Every question the business asks about customers became one more finder in
`CustomerRepository`, each repeating `Active`, `Country` and `Orders` checks in a new
combination. `queries.go` writes the same conditions a second time as SQL, gluing values into
the text, so a country called `x' OR '1'='1` reads every row.

Refactor it to the **Specification** pattern, the Go way: a question is a **value**, one of six
small structs closed under an interface with an unexported marker method. `And`, `Or` and `Not`
hold other specs. The same spec then has two **interpreters**, each a type switch: one answers
it in memory, the other turns it into a parameterised SQL `WHERE` clause. A new question needs
no new code; a new interpreter needs no change to the specs.

The finders stay for their callers (the visible tests pin them and pass before you start), but
each becomes one line. `queries.go` changes its API: its old functions go away.

## The target design

In `spec.go`: `type CustomerSpec interface { isCustomerSpec() }` and the six specs
`IsActive{}`, `InCountry{Country}`, `MinOrders{Count}` (orders ≥ count), `And{Left, Right}`,
`Or{Left, Right}` and `Not{Spec}`, plus `Satisfies(spec, customer) bool`, the in-memory
interpreter. Specs are comparable values: two equal specs compare `==`.

In `queries.go`: `SqlWhere{Clause string; Params []any}` and `Where(spec) SqlWhere`:

| Spec | Clause | Params |
| --- | --- | --- |
| `IsActive` | `active = TRUE` | none |
| `InCountry{c}` | `country = ?` | `c` |
| `MinOrders{n}` | `orders >= ?` | `n` |
| `And{l, r}` | `(` l ` AND ` r `)` | l's, then r's |
| `Or{l, r}` | `(` l ` OR ` r `)` | l's, then r's |
| `Not{s}` | `NOT ` s, with s wrapped in parentheses unless it already starts with `(` | s's |

So `And{And{IsActive{}, InCountry{"PT"}}, MinOrders{10}}` renders
`((active = TRUE AND country = ?) AND orders >= ?)` with params `["PT", 10]`.
`CustomerRepository` adds `FindAll(spec)` and `Count(spec)`.

## What the grading tests check

- The old finders, and new questions answered by `FindAll` and `Count` alone.
- Specs are plain comparable values.
- The SQL clauses and parameter order above; a hostile value stays in `Params`, never in the
  text.
- `spec.go` gives the unexported marker to exactly the six specs.
- `repository.go` has no loops, no `if` and no `.Active`, `.Country` or `.Orders`; both
  interpreters use a type switch and no type assertion; `queries.go` has no `'` anywhere
  (rune literals included).
- `go vet` and `gofmt` are happy.

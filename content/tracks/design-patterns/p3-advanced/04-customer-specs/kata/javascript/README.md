# Customer Specs (TypeScript)

Every question the business asks about customers became one more finder in
`CustomerRepository`, each repeating `active`, `country` and `orders` checks in a new
combination. `customerQueries.ts` writes the same conditions a second time as SQL, gluing
values into the text, so a country called `x' OR '1'='1` reads every row.

Refactor it to the **Specification** pattern, the TypeScript way: a question is plain, frozen
**data**, a discriminated union of six kinds, combined with the functions `and`, `or` and
`not`. The same spec then has two **interpreters**, each a `switch` on `kind`: one answers it
in memory, the other turns it into a parameterised SQL `WHERE` clause. A new question needs no
new code; a new interpreter needs no change to the specs.

The finders stay for their callers (the visible tests pin them and pass before you start), but
each becomes one line. `customerQueries.ts` changes its API: its old functions go away.

## The target design

In `customerSpec.ts`:

```ts
export type CustomerSpec =
  | { readonly kind: "active" }
  | { readonly kind: "inCountry"; readonly country: string }
  | { readonly kind: "minOrders"; readonly count: number }      // orders >= count
  | { readonly kind: "and"; readonly left: CustomerSpec; readonly right: CustomerSpec }
  | { readonly kind: "or"; readonly left: CustomerSpec; readonly right: CustomerSpec }
  | { readonly kind: "not"; readonly spec: CustomerSpec };
```

with the factories `active()`, `inCountry(country)`, `minOrders(count)`, `and(left, right)`,
`or(left, right)` and `not(spec)` (each returns a frozen object), and
`isSatisfiedBy(spec, customer)`, the in-memory interpreter.

In `customerQueries.ts`: `interface SqlWhere { clause; params }` and `where(spec)`:

| Spec | Clause | Params |
| --- | --- | --- |
| `active` | `active = TRUE` | none |
| `inCountry(c)` | `country = ?` | `c` |
| `minOrders(n)` | `orders >= ?` | `n` |
| `and(l, r)` | `(` l ` AND ` r `)` | l's, then r's |
| `or(l, r)` | `(` l ` OR ` r `)` | l's, then r's |
| `not(s)` | `NOT ` s, with s wrapped in parentheses unless it already starts with `(` | s's |

So `and(and(active(), inCountry("PT")), minOrders(10))` renders
`((active = TRUE AND country = ?) AND orders >= ?)` with params `["PT", 10]`.
`CustomerRepository` adds `findAll(spec)` and `count(spec)`.

## What the grading tests check

- The old finders, and new questions answered by `findAll` and `count` alone.
- The factories build plain, frozen objects.
- The SQL clauses and parameter order above; a hostile value stays in `params`, never in the
  text.
- Type-level tests: `CustomerSpec["kind"]` is exactly the six kinds.
- `CustomerRepository` has no loops, no `if` and no `.active`, `.country` or `.orders`; both
  interpreters `switch` on `kind` with no `instanceof`; `customerQueries.ts` has no `'`
  anywhere (comments included).

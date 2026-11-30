# Customer Specs (Python)

Every question the business asks about customers became one more finder in
`CustomerRepository`, each repeating `active`, `country` and `orders` checks in a new
combination. `customer_queries.py` writes the same conditions a second time as SQL, gluing
values into the text, so a country called `x' OR '1'='1` reads every row.

Refactor it to the **Specification** pattern: a question is a **value**, built from a small
closed family of frozen dataclasses and combined with `&`, `|` and `~`. The same spec then has
two **interpreters**: one answers it in memory, the other turns it into a parameterised SQL
`WHERE` clause. A new question needs no new code; a new interpreter needs no change to the
specs.

The finders stay for their callers (the visible tests pin them and pass before you start), but
each becomes one line. `customer_queries.py` changes its API: its old functions go away.

## The target design

In `customer_spec.py`:

| Name | What it is |
| --- | --- |
| `CustomerSpec` | the base: `__and__` → `And(self, other)`, `__or__` → `Or(self, other)`, `__invert__` → `Not(self)`, and `is_satisfied_by(customer)`, the in-memory interpreter, a `match` over the specs |
| `IsActive()`, `InCountry(country)`, `MinOrders(count)`, `And(left, right)`, `Or(left, right)`, `Not(spec)` | the six specs, each a frozen dataclass subclassing `CustomerSpec` |
| `active()`, `in_country(country)`, `min_orders(count)` | factories (`min_orders(n)` means orders ≥ n) |

In `customer_queries.py`: `SqlWhere(clause, params)`, a frozen dataclass whose `params` is a
tuple, and `where(spec)`, the SQL interpreter (another `match`):

| Spec | Clause | Params |
| --- | --- | --- |
| `IsActive` | `active = TRUE` | none |
| `InCountry(c)` | `country = ?` | `c` |
| `MinOrders(n)` | `orders >= ?` | `n` |
| `And(l, r)` | `(` l ` AND ` r `)` | l's, then r's |
| `Or(l, r)` | `(` l ` OR ` r `)` | l's, then r's |
| `Not(s)` | `NOT ` s, with s wrapped in parentheses unless it already starts with `(` | s's |

So `active() & in_country("PT") & min_orders(10)` renders
`((active = TRUE AND country = ?) AND orders >= ?)` with params `("PT", 10)`.
`CustomerRepository` adds `find_all(spec)` and `count(spec)`.

## What the grading tests check

- The old finders, and new questions answered by `find_all` and `count` alone.
- The operators build plain, comparable dataclasses.
- The SQL clauses and parameter order above; a hostile value stays in `params`, never in the
  text.
- Exactly the six specs subclass `CustomerSpec`, each frozen; `SqlWhere` is frozen too.
- `customer_repository.py` has no loops, no `if` and no `.active`, `.country` or `.orders`;
  both interpreters use `match` and no `isinstance`; `customer_queries.py` has no `'` anywhere.

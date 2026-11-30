# Customer Specs (C#)

Every question the business asks about customers became one more finder in
`CustomerRepository`, each repeating `Active`, `Country` and `Orders` checks in a new
combination. `CustomerQueries` writes the same conditions a second time as SQL, gluing values
into the text, so a country called `x' OR '1'='1` reads every row.

Refactor it to the **Specification** pattern, the C# way: a question is a **value**, a closed
family of records nested in an abstract record with a private constructor, combined with the
operators `&`, `|` and `!`. The same spec then has two **interpreters**: one answers it in
memory, the other turns it into a parameterised SQL `WHERE` clause. A new question needs no new
code; a new interpreter needs no change to the specs.

The finders stay for their callers (the visible tests pin them and pass before you start), but
each becomes one line. `CustomerQueries` changes its API: its old methods go away.

## The target design

```csharp
public abstract record CustomerSpec
{
    private CustomerSpec() { }
    public static CustomerSpec operator &(CustomerSpec left, CustomerSpec right)  // new And(left, right)
    public static CustomerSpec operator |(CustomerSpec left, CustomerSpec right)  // new Or(left, right)
    public static CustomerSpec operator !(CustomerSpec spec)                      // new Not(spec)
    public bool IsSatisfiedBy(Customer customer)                                  // the in-memory interpreter

    public sealed record IsActive : CustomerSpec;
    public sealed record InCountry(string Country) : CustomerSpec;
    public sealed record MinOrders(int Count) : CustomerSpec;                     // Orders >= Count
    public sealed record And(CustomerSpec Left, CustomerSpec Right) : CustomerSpec;
    public sealed record Or(CustomerSpec Left, CustomerSpec Right) : CustomerSpec;
    public sealed record Not(CustomerSpec Spec) : CustomerSpec;
}
```

`using static Dojo.CustomerSpec;` lets you write `new IsActive() & new InCountry("PT")`.
`CustomerQueries.Where(spec)` returns `sealed record SqlWhere(string Clause,
IReadOnlyList<object> Params)`:

| Spec | Clause | Params |
| --- | --- | --- |
| `IsActive` | `active = TRUE` | none |
| `InCountry(c)` | `country = ?` | `c` |
| `MinOrders(n)` | `orders >= ?` | `n` |
| `And(l, r)` | `(` l ` AND ` r `)` | l's, then r's |
| `Or(l, r)` | `(` l ` OR ` r `)` | l's, then r's |
| `Not(s)` | `NOT ` s, with s wrapped in parentheses unless it already starts with `(` | s's |

So `new IsActive() & new InCountry("PT") & new MinOrders(10)` renders
`((active = TRUE AND country = ?) AND orders >= ?)` with params `["PT", 10]`.
`CustomerRepository` adds `FindAll(spec)` and `Count(spec)`.

## What the grading tests check

- The old finders, and new questions answered by `FindAll` and `Count` alone.
- The operators build plain, comparable records.
- The SQL clauses and parameter order above; a hostile value stays in `Params`, never in the
  text.
- `CustomerSpec` is an abstract record whose own constructor is private, with exactly the six
  sealed records nested in it; `SqlWhere` is a record.
- `CustomerRepository` has no loops, no `if` and no `.Active`, `.Country` or `.Orders`; both
  interpreters use a `switch` and no `is` checks; `CustomerQueries.cs` has no `'` anywhere.

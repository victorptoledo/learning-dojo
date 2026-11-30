# Shipping Rules (Go)

`ShippingCalculator.QuoteCents(method, parcel)` prices a parcel with one long `if/else`
chain, one branch per shipping method. Adding a carrier means editing that method again, and
the rules of one method cannot be used or tested on their own.

Refactor it to the **Strategy** pattern, the Go way: a strategy is a function type. Each
method's pricing is a `ShippingRule`, a small **factory** names the built-in rules, and the
calculator only looks rules up. The prices must stay exactly the same: the visible tests pin
them and pass before you start.

## The target design

| Where | What |
| --- | --- |
| `rules.go` | `type ShippingRule func(parcel Parcel) (int64, error)`: a rule that cannot ship a parcel returns an error. The functions `Standard`, `Express`, `Pickup` and `Freight` are rules; `BuiltIn()` returns the four in a map by name. |
| `NewShippingCalculator(rules map[string]ShippingRule)` | any rules; it keeps its own copy (`maps.Clone`) |
| `DefaultCalculator()` | the built-in rules |
| `QuoteCents(method, parcel)` | applies the rule; an unknown method returns the error `unknown shipping method: <method>` |
| `Methods() []string` | the method names, sorted |
| `With(method, rule)` | a **new** calculator that also knows `method`; the original is unchanged |
| `Cheapest(parcel) (string, error)` | the method with the lowest price, skipping methods whose rule returns an error; ties go to the name that sorts first; none left is an error |

The prices, as the current code computes them:

| Method | Price in cents |
| --- | --- |
| standard | 499, plus 150 per started kilo above 2 kg, plus 700 outside `PT`, plus 300 if fragile |
| express | 1299 plus 250 per started kilo, doubled outside `PT`, then plus 300 if fragile |
| pickup | 199; refuses parcels over 10 kg and outside `PT` |
| freight | 4500 plus 80 per started kilo; refuses parcels under 30 kg |

## What the grading tests check

- The prices and refusals above, for each rule alone and through the calculator.
- A rule written as a function literal in the test (a "drone" service) works without
  changing any of your code: the calculator is open for extension and closed for
  modification.
- `ShippingRule` is `func(Parcel) (int64, error)`.
- `ShippingCalculator` has one field, its map of rules, and `calculator.go` has no `switch`
  and no `==`/`!=` on method names or string literals: it looks rules up instead.
- `go vet` and `gofmt` are happy.

> Tip: move one branch at a time into `rules.go` as a function, run the visible tests, then
> repeat. The duplicated "fragile" and "abroad" checks become private helpers.

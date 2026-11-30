# Shipping Rules (C#)

`ShippingCalculator.QuoteCents(method, parcel)` prices a parcel with one long `if/else`
chain, one branch per shipping method. Adding a carrier means editing that method again, and
the rules of one method cannot be used or tested on their own.

Refactor it to the **Strategy** pattern, the C# way: a strategy is a delegate, so a lambda or
a method group is a rule. A small **factory** names the built-in rules, and the calculator
only looks rules up. The prices must stay exactly the same: the visible tests pin them and
pass before you start.

## The target design

| Type | What it does |
| --- | --- |
| `delegate long ShippingRule(Parcel parcel)` | one way of pricing a parcel. A rule that cannot ship a parcel throws `ArgumentException`. |
| `static class ShippingRules` | `Standard`, `Express`, `Pickup` and `Freight`, static methods with the rule's shape; `BuiltIn()` returns the four by name as an `IReadOnlyDictionary<string, ShippingRule>` |
| `ShippingCalculator()` | the built-in rules |
| `ShippingCalculator(IReadOnlyDictionary<string, ShippingRule> rules)` | any rules; keeps its own copy (a `FrozenDictionary` is a good fit) |
| `QuoteCents(string? method, Parcel parcel)` | applies the rule; an unknown or `null` method throws `ArgumentException("unknown shipping method: <method>")` |
| `IReadOnlyList<string> Methods` | the method names, sorted (ordinal) |
| `ShippingCalculator With(string method, ShippingRule rule)` | a **new** calculator that also knows `method`; the original is unchanged |
| `string Cheapest(Parcel parcel)` | the method with the lowest price, skipping methods whose rule throws `ArgumentException`; ties go to the name that sorts first; none left throws `ArgumentException` |

The prices, as the current code computes them:

| Method | Price in cents |
| --- | --- |
| standard | 499, plus 150 per started kilo above 2 kg, plus 700 outside `PT`, plus 300 if fragile |
| express | 1299 plus 250 per started kilo, doubled outside `PT`, then plus 300 if fragile |
| pickup | 199; refuses parcels over 10 kg and outside `PT` |
| freight | 4500 plus 80 per started kilo; refuses parcels under 30 kg |

## What the grading tests check

- The prices and refusals above, for each rule alone and through the calculator.
- A rule written as a lambda in the test (a "drone" service) works without changing any of
  your classes: the calculator is open for extension and closed for modification.
- `ShippingRule` is a delegate from `Parcel` to `long`.
- `ShippingCalculator` holds only its dictionary of rules and has no `switch` and no
  comparison of method names (`==`, `!=`, `Equals`): it looks rules up instead of branching.

> Tip: move one branch at a time into `ShippingRules` as a static method, run the visible
> tests, then repeat. The duplicated "fragile" and "abroad" checks become private helpers.

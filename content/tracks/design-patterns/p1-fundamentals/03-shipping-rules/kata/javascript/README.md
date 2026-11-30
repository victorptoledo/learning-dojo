# Shipping Rules (TypeScript)

`ShippingCalculator.quoteCents(method, parcel)` prices a parcel with one long `if/else`
chain, one branch per shipping method. Adding a carrier means editing that method again, and
the rules of one method cannot be used or tested on their own.

Refactor it to the **Strategy** pattern, the TypeScript way: a strategy is a function type.
Each method's pricing is a `ShippingRule`, a small **factory** names the built-in rules, and
the calculator only looks rules up. The prices must stay exactly the same: the visible tests
pin them and pass before you start.

## The target design

| Module | What it exports |
| --- | --- |
| `shippingRule.ts` | `type ShippingRule = (parcel: Parcel) => number`. A rule that cannot ship a parcel throws a `RangeError`. Also `accepts(rule, parcel)`: true unless the rule refuses with a `RangeError`. |
| `shippingRules.ts` | the rules `standard`, `express`, `pickup` and `freight`; `builtIn()` returns the four in a `Map` by name |
| `new ShippingCalculator(rules = builtIn())` | any `ReadonlyMap` of rules; it keeps its own copy |
| `quoteCents(method, parcel)` | applies the rule; an unknown or `null` method throws `RangeError("unknown shipping method: <method>")` |
| `methods()` | the method names, sorted |
| `with(method, rule)` | a **new** calculator that also knows `method`; the original is unchanged |
| `cheapest(parcel)` | the method with the lowest price, skipping methods that refuse the parcel; ties go to the name that sorts first; none left throws a `RangeError` |

The prices, as the current code computes them:

| Method | Price in cents |
| --- | --- |
| standard | 499, plus 150 per started kilo above 2 kg, plus 700 outside `PT`, plus 300 if fragile |
| express | 1299 plus 250 per started kilo, doubled outside `PT`, then plus 300 if fragile |
| pickup | 199; refuses parcels over 10 kg and outside `PT` |
| freight | 4500 plus 80 per started kilo; refuses parcels under 30 kg |

## What the grading tests check

- The prices and refusals above, for each rule alone and through the calculator.
- A rule written as an arrow function in the test (a "drone" service) works without changing
  any of your modules: the calculator is open for extension and closed for modification.
- `ShippingRule` is a function type taking one `Parcel`.
- `ShippingCalculator` holds only its `Map` of rules and never switches on or compares method
  names: it looks rules up instead of branching on them.

> Tip: move one branch at a time into `shippingRules.ts` as an arrow function, run the visible
> tests, then repeat. The duplicated "fragile" and "abroad" checks become private helpers.

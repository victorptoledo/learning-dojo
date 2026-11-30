# Shipping Rules (Python)

`ShippingCalculator.quote_cents(method, parcel)` prices a parcel with one long `if/elif`
chain, one branch per shipping method. Adding a carrier means editing that method again, and
the rules of one method cannot be used or tested on their own.

Refactor it to the **Strategy** pattern, the Python way: a strategy is just a function. Each
method's pricing is a function of a parcel, a small **factory** names the built-in rules, and
the calculator only looks rules up. The prices must stay exactly the same: the visible tests
pin them and pass before you start.

## The target design

| Where | What |
| --- | --- |
| `shipping_rules.py` | `type ShippingRule = Callable[[Parcel], int]`; the functions `standard`, `express`, `pickup` and `freight`, each a rule; `built_in()` returns the four in a dict by name. A rule that cannot ship a parcel raises `ValueError`. |
| `ShippingCalculator(rules=None)` | `None` means the built-in rules; any mapping of rules otherwise. It keeps its own read-only copy. |
| `quote_cents(method, parcel)` | applies the rule; an unknown or `None` method raises `ValueError("unknown shipping method: <method>")` |
| `methods()` | the method names, sorted, as a list |
| `with_rule(method, rule)` | a **new** calculator that also knows `method`; the original is unchanged (`with` is a Python keyword) |
| `cheapest(parcel)` | the method with the lowest price, skipping methods whose rule raises `ValueError`; ties go to the name that sorts first; none left raises `ValueError` |

The prices, as the current code computes them:

| Method | Price in cents |
| --- | --- |
| standard | 499, plus 150 per started kilo above 2 kg, plus 700 outside `PT`, plus 300 if fragile |
| express | 1299 plus 250 per started kilo, doubled outside `PT`, then plus 300 if fragile |
| pickup | 199; refuses parcels over 10 kg and outside `PT` |
| freight | 4500 plus 80 per started kilo; refuses parcels under 30 kg |

## What the grading tests check

- The prices and refusals above, for each rule alone and through the calculator.
- A rule written in the test (a "drone" service) works without changing any of your code:
  the calculator is open for extension and closed for modification.
- `ShippingRule` is a type alias, and each built-in rule is a plain function of one parcel.
- `ShippingCalculator` holds only its mapping of rules and has no `==`/`!=`, `match` or
  `isinstance` in it: it looks rules up instead of branching on names.

> Tip: move one branch at a time into `shipping_rules.py` as a function, run the visible
> tests, then repeat. The duplicated "fragile" and "abroad" checks become private helpers.

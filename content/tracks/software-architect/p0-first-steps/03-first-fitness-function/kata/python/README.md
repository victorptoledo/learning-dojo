# Your First Fitness Function (Python)

The shop in `shop` has three packages and one rule, written on a wiki page nobody reads:

> **The domain (`shop.domain`) uses nothing from `shop.application` or `shop.infra`.**
> Infrastructure depends on the domain, never the other way round.

The rule is already broken twice. You will make it a test that fails, then fix the code.

## Part 1: the rule as code

`fitness/import_graph.py` is given. `scan("shop")` parses the source files with `ast` and
returns every module mapped to the modules it imports
(`"shop.domain.order" -> {"shop.infra.order_row", "dataclasses", ...}`). It sees imports at the
top of a file, inside a function and under `if TYPE_CHECKING`.

Write `violations(graph, from_package, forbidden_packages)` in `fitness/rules.py`:

- for every module **in** `from_package`, everything it uses that is **in** one of the
  forbidden packages is a violation, written `"<from> -> <used>"`;
- a module is in a package when it is the package itself or its name starts with the package
  name followed by a dot, so subpackages count, and `shop.infrastructure.x` is **not** in
  `shop.infra`;
- the result is sorted, without duplicates, and empty when the rule holds.

The architecture test (`tests/test_architecture.py`) applies it to the shop. Run it: it lists
what is wrong.

## Part 2: make it green

- `Order.to_row` builds an `infra` row. Remove it; `PlaceOrder` (application) builds the
  `OrderRow` from the order's id, its number of lines and the euro total.
- `PriceConverter` creates an `FxApiClient`. Give the domain a **port**:

| Type | What it does |
| --- | --- |
| `shop.domain.exchange_rates.ExchangeRates` | a `Protocol` with `to_euro(currency) -> Decimal`: how many euros one unit of `currency` is worth |
| `shop.domain.price_converter.PriceConverter` | `PriceConverter(rates)`; `to_euro_cents(cents, currency)`: `EUR` is returned as is **without** asking the rates; otherwise `cents × rate`, rounded half to even to whole cents |
| `shop.infra.fx_api_rates.FxApiRates` | `FxApiRates(client)` provides `ExchangeRates` with `client.quote(currency + "EUR")` |
| `shop.app` | `place_order(table)` wires the real adapter into `PlaceOrder` |

`PlaceOrder.place(order)` keeps its behaviour: it converts the order total to euro cents,
inserts the row and returns the euro total. The client, `OrderRow` and `OrderTable` stay as
they are.

## What the grading tests check

- `violations` on small graphs: subpackages, the `infra` / `infrastructure` trap, sorting,
  duplicates, a clean graph.
- The shop's own graph, read from the source: the domain uses nothing from application or
  infra, and `ExchangeRates` is a protocol (or an abstract class) in the domain.
- The prices: conversions with fake rates, half-even rounding, euros that never ask for a rate,
  and the row the table receives.

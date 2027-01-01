# Your First Fitness Function (Go)

The shop in `dojo/shop` has three packages and one rule, written on a wiki page nobody reads:

> **The domain (`dojo/shop/domain`) uses nothing from `dojo/shop/application` or
> `dojo/shop/infra`.** Infrastructure depends on the domain, never the other way round.

The rule is already broken twice. You will make it a test that fails, then fix the code.

## Part 1: the rule as code

`fitness/importgraph.go` is given. `fitness.Scan("dojo/shop")` parses the source files and
returns every package mapped to the packages it imports
(`"dojo/shop/domain" -> ["dojo/shop/infra", "errors", ...]`). In Go the package is the unit of
dependency, so the graph has one entry per package, not per type.

Write `fitness.Violations(graph, from, forbidden)` in `fitness/rules.go`:

- for every package **in** `from`, everything it uses that is **in** one of the `forbidden`
  packages is a violation, written `"<from> -> <used>"`;
- a package is in another one when it is that package or its path starts with it followed by a
  slash, so `dojo/shop/infra/db` is in `dojo/shop/infra` and `dojo/shop/infrastructure` is
  **not**;
- the result is sorted, without duplicates, and empty when the rule holds.

The architecture test (`architecture_test.go`) applies it to the shop. Run it: it lists what is
wrong.

## Part 2: make it green

- `Order.ToRow` builds an `infra.OrderRow`. Remove it; `PlaceOrder` (application) builds the
  row from the order's id, its number of lines and the euro total.
- `PriceConverter` creates an `infra.FxAPIClient`. Give the domain a **port**:

| Type | What it does |
| --- | --- |
| `domain.ExchangeRates` | an interface with `ToEuro(currency string) (int64, error)`: how many **millionths of a euro** one unit of `currency` is worth |
| `domain.PriceConverter` | `domain.NewPriceConverter(rates)`; `ToEuroCents(cents, currency) (int64, error)`: `EUR` is returned as is **without** asking the rates; otherwise `cents × rate`, rounded half to even to whole cents (`divideHalfEven` in `shop/domain/rounding.go` is given), and an error from the rates is returned |
| `infra.FxAPIRates` | `infra.NewFxAPIRates(client)` provides `domain.ExchangeRates` with `client.Quote(currency + "EUR")`; it does not have to name the interface |
| `dojo/shop` | `shop.PlaceOrder(table)` wires the real adapter into `PlaceOrder` |

`PlaceOrder.Place(order)` keeps its behaviour: it converts the order total to euro cents,
inserts the row and returns the euro total, or the first error. The client, `OrderRow` and
`OrderTable` stay as they are.

## What the grading tests check

- `fitness.Violations` on small graphs: nested packages, the `infra` / `infrastructure` trap,
  sorting, duplicates, a clean graph.
- The shop's own graph, read from the source: the domain uses nothing from application or
  infra, and `domain.ExchangeRates` is an interface.
- The prices: conversions with fake rates, half-even rounding, euros that never ask for a rate,
  and the row the table receives.

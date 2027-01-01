# Your First Fitness Function (C#)

The shop in `Dojo.Shop` has three namespaces and one rule, written on a wiki page nobody reads:

> **The domain (`Dojo.Shop.Domain`) uses nothing from `Dojo.Shop.Application` or
> `Dojo.Shop.Infra`.** Infrastructure depends on the domain, never the other way round.

The rule is already broken twice. You will make it a test that fails, then fix the code.

## Part 1: the rule as code

`Fitness/ClassGraph.cs` is given. `ClassGraph.Scan("Dojo.Shop")` reads the compiled types by
reflection, down to their IL, and returns every type mapped to the types it uses
(`"Dojo.Shop.Domain.Order" -> {"Dojo.Shop.Infra.OrderRow", "System.String", ...}`). It sees
fields, parameters, generic arguments, local variables and static calls.

Write `Rules.Violations(graph, fromNamespace, forbiddenNamespaces)` in `Fitness/Rules.cs`:

- for every type **in** `fromNamespace`, everything it uses that is **in** one of the forbidden
  namespaces is a violation, written `"<from> -> <used>"`;
- a type is in a namespace when its name starts with the namespace followed by a dot, so nested
  namespaces count, and `Dojo.Shop.Infrastructure.X` is **not** in `Dojo.Shop.Infra`;
- the result is sorted, without duplicates, and empty when the rule holds.

The architecture test (`tests/ArchitectureTest.cs`) applies it to the shop. Run it: it lists
what is wrong.

## Part 2: make it green

- `Order.ToRow` builds an `Infra.OrderRow`. Remove it; `PlaceOrder` (application) builds the
  row from the order's id, its number of lines and the euro total.
- `PriceConverter` creates an `Infra.FxApiClient`. Give the domain a **port**:

| Type | What it does |
| --- | --- |
| `Domain.IExchangeRates` | an interface with `decimal ToEuro(string currency)`: how many euros one unit of `currency` is worth |
| `Domain.PriceConverter` | `new PriceConverter(rates)`; `long ToEuroCents(long cents, string currency)`: `EUR` is returned as is **without** asking the rates; otherwise `cents × rate`, rounded half to even to whole cents |
| `Infra.FxApiRates` | `new FxApiRates(client)` provides `IExchangeRates` with `client.Quote(currency + "EUR")` |
| `Dojo.Shop.App` | `App.PlaceOrder(table)` wires the real adapter into `PlaceOrder` |

`PlaceOrder.Place(order)` keeps its behaviour: it converts the order total to euro cents,
inserts the row and returns the euro total. The client, `OrderRow` and `OrderTable` stay as
they are.

## What the grading tests check

- `Rules.Violations` on small graphs: nested namespaces, the `infra` / `infrastructure` trap,
  sorting, duplicates, a clean graph.
- The shop's own graph, read from the compiled types: the domain uses nothing from application
  or infra, and `IExchangeRates` is an interface in the domain.
- The prices: conversions with fake rates, half-even rounding, euros that never ask for a rate,
  and the row the table receives.

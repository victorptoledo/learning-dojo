# Your First Fitness Function (TypeScript)

The shop in `shop/` has three folders and one rule, written on a wiki page nobody reads:

> **The domain (`shop/domain`) uses nothing from `shop/application` or `shop/infra`.**
> Infrastructure depends on the domain, never the other way round.

The rule is already broken twice. You will make it a test that fails, then fix the code.

## Part 1: the rule as code

`fitness/importGraph.ts` is given. `scan("shop")` reads the source files and returns every file
mapped to the files it imports (`"shop/domain/order.ts" -> {"shop/infra/orderRow.ts", ...}`).
It sees `import`, `import type`, `export ... from` and `import()`.

Write `violations(graph, fromFolder, forbiddenFolders)` in `fitness/rules.ts`:

- for every file **in** `fromFolder`, everything it uses that is **in** one of the forbidden
  folders is a violation, written `"<from> -> <used>"`;
- a file is in a folder when its path starts with the folder followed by a slash, so subfolders
  count, and `shop/infrastructure/x.ts` is **not** in `shop/infra`;
- the result is sorted, without duplicates, and empty when the rule holds.

The architecture test (`tests/architecture.test.ts`) applies it to the shop. Run it: it lists
what is wrong.

## Part 2: make it green

- `toRow` in `shop/domain/order.ts` builds an `infra` row. Remove it; `PlaceOrder`
  (application) builds the `OrderRow` from the order's id, its number of lines and the euro
  total.
- `PriceConverter` creates an `FxApiClient`. Give the domain a **port**:

| Type | What it does |
| --- | --- |
| `ExchangeRates` in `shop/domain/exchangeRates.ts` | an interface with `toEuro(currency: string): number`: how many **millionths of a euro** one unit of `currency` is worth |
| `PriceConverter` | `new PriceConverter(rates)`; `toEuroCents(cents, currency)`: `EUR` is returned as is **without** asking the rates; otherwise `cents × rate`, rounded half to even to whole cents (`divideHalfEven` in `shop/domain/rounding.ts` is given) |
| `FxApiRates` in `shop/infra/fxApiRates.ts` | `new FxApiRates(client)` provides `ExchangeRates` with `client.quote(currency + "EUR")` |
| `shop/app.ts` | `placeOrder(table)` wires the real adapter into `PlaceOrder` |

`PlaceOrder.place(order)` keeps its behaviour: it converts the order total to euro cents,
inserts the row and returns the euro total. The client, `OrderRow` and `OrderTable` stay as
they are.

## What the grading tests check

- `violations` on small graphs: subfolders, the `infra` / `infrastructure` trap, sorting,
  duplicates, a clean graph.
- The shop's own graph, read from the source: the domain uses nothing from application or
  infra, and `ExchangeRates` is a port in the domain.
- The prices: conversions with fake rates, half-even rounding, euros that never ask for a rate,
  and the row the table receives.

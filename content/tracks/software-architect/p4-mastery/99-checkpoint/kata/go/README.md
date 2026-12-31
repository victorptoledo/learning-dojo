# Strangle the Pricing Engine (Go, final exam)

The shop prices every cart line with `priceengine.Calc` in `dojo/legacy/priceengine`, written
in 2009: string codes for categories (`"BK"`, `"EL"`, `"GR"`) and customers (`"M"`, `"G"`),
magic numbers, and integer rounding that every invoice since depends on. The package `checkout`
calls it directly. Nobody dares to touch it, and a rewrite in one go would have to be right on
its first day.

You migrate it **incrementally**, the way the whole track has taught: put pricing behind a port
(branch by abstraction), grow a modern implementation next to the old one, route each category
through a **strangler** that can run both in parallel, and cut a category over only when the
parallel run is clean. Then guard the new shape with **fitness functions and a ratchet**, and
**record the decision**.

`legacy/priceengine` and `shop/reports` are given: do not change them. The report still uses
the engine; migrating it is next quarter's work.

## What the engine does

| Category | Price of a line (`base = unit × quantity`, in cents) |
| --- | --- |
| `BK` books | members get 5 % off the base; from 10 items, 10 % off (after the member discount) |
| `EL` electronics | from 3 items, 3 % off the base; then an eco fee of 150 cents **per item** |
| `GR` grocery | a base under 1000 cents gets 300 cents of handling; then members get 10 % off (the handling included) |

Every percentage is `cents * percent / 100` in `int64` arithmetic, rounded down at each step. A
quantity below 1 or a unit price below 0 is an error.

## The target design

| Where | What it holds |
| --- | --- |
| `shop/pricing` | `Category`, a string type: `Books`, `Electronics`, `Grocery` (`"books"`, ...); `Request{Category, UnitPriceCents int64, Quantity int, Member bool}`; the port `Pricer`: `PriceCents(Request) (int64, error)` |
| `shop/pricing/legacy` | `legacy.Pricing{}` provides the port: the only adapter that speaks the engine's codes |
| `shop/pricing/modern` | `modern.Pricing{}` provides the port with the same results **to the cent**, and refuses the same bad lines |
| `shop/pricing/strangler` | `Mode`: `Legacy`, `Shadow`, `Modern`; `Mismatch{Request, LegacyCents int64, Modern string}`; `strangler.New(legacy, modern pricing.Pricer) *Pricing`, which provides the port too |
| `shop/checkout` | `Line{SKU, Category, UnitPriceCents, Quantity}`, with a `pricing.Category`; `checkout.New(pricer) *Checkout` with `TotalCents(lines []Line, member bool) (int64, error)`: one request per line |
| `shop/shop.go` | the composition root: `Shop{Checkout, Pricing}` and `shop.New() *Shop`. It wires legacy and modern into the strangler |

### The strangler

- `Mode(category)`: every category starts on `Legacy`.
- `PriceCents(request)` follows the category's mode:
  - **legacy**: only the legacy pricing answers; the modern one is not called;
  - **shadow**: the legacy pricing answers, and then the modern one is asked the same question.
    When its price differs, or it returns an error, the strangler logs a `Mismatch` whose
    `Modern` is the price as text (`"1234"`) or `"error: <message>"`, and still returns the
    legacy price. A modern failure must never fail the customer. When the legacy pricing fails,
    the error goes to the caller and the modern one is not asked;
  - **modern**: only the modern pricing answers.
- `Route(category, mode) error`: legacy and shadow are always allowed (rolling back is a
  configuration change). Entering shadow from another mode starts a **new shadow run** for that
  category; routing to shadow again while in it changes nothing. Modern is allowed only while
  the category is in shadow and its current run has compared **at least 3** prices with **no**
  mismatch; otherwise the error `books needs a clean shadow run first` (with the category) and
  nothing changes.
- `Mismatches()`: every mismatch so far, oldest first, as a copy.

### The fitness functions

`fitness.Violations(graph)` takes the graph of `Scan` and returns the sorted slice of
violations of three rules. The **root** is the package `dojo/shop` itself, not the packages
below it. A folder holds its own package and every package below it: `dojo/legacy` does not
hold `dojo/legacytools`.

| Rule | Violation, one per package and forbidden target |
| --- | --- |
| only the legacy adapter (and the root) uses the engine | `"legacy: <package> -> <target>"` for a package outside `dojo/shop/pricing/legacy` and the root that imports a package of `dojo/legacy` |
| the new code does not lean on the old | `"modern: <package> -> <target>"` for a package of `dojo/shop/pricing/modern` that imports one of `dojo/shop/pricing/legacy` or `dojo/shop/pricing/strangler` |
| callers use the port | `"api: <package> -> <target>"` for a package outside `dojo/shop/pricing` and the root that imports a package below `dojo/shop/pricing` (the port is `dojo/shop/pricing` itself) |

`suite_test.go` ratchets the shop against `fitness-baseline.txt`: a violation that is not in
the baseline fails the build, and a baseline line that is no longer a violation must be
removed. The baseline you are given lists today's two violations. When the checkout stops using
the engine, its line has to go; the report's line stays.

### The decision record

Write `docs/adr/0001-strangle-the-pricing-engine.md` (any `NNNN-short-title.md` name works)
from `docs/adr/template.md`: a `# ` title, then `## Status` (`Accepted` or `Proposed`),
`## Context`, `## Decision` and `## Consequences`, in that order, each with a few real
sentences. Say how the new pricing is checked against the old one.

## What the grading tests check

- The modern pricing and the legacy adapter against the engine on every category, 10 unit
  prices, 8 quantities and both customer types; the bad lines.
- The strangler: modes per category, who is asked in each mode, the mismatch log, failures on
  either side, cut-over rules, rollbacks and new shadow runs.
- The checkout and the wired shop, before and after a full migration.
- The graph, independently of your rules: the checkout knows only the port; the modern code
  knows neither the engine nor the strangler; the strangler and the port know no engine.
- Your rules on small graphs, the real shop against the baseline (no new, no fixed violations),
  and the decision record.

The visible tests describe the target design, so they do not compile until it exists.

> Tip: this is the order of a real migration. Each step leaves the shop working: the port and
> the legacy adapter first (nothing changes for the customer), then the strangler on legacy,
> then the modern rules one category at a time, checked in shadow.

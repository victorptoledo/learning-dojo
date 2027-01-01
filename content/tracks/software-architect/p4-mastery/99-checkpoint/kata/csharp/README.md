# Strangle the Pricing Engine (C#, final exam)

The shop prices every cart line with `Dojo.Legacy.PriceEngine`, written in 2009: string codes
for categories (`"BK"`, `"EL"`, `"GR"`) and customers (`"M"`, `"G"`), magic numbers, and
integer rounding that every invoice since depends on. `Checkout` calls it directly. Nobody
dares to touch it, and a rewrite in one go would have to be right on its first day.

You migrate it **incrementally**, the way the whole track has taught: put pricing behind a port
(branch by abstraction), grow a modern implementation next to the old one, route each category
through a **strangler** that can run both in parallel, and cut a category over only when the
parallel run is clean. Then guard the new shape with **fitness functions and a ratchet**, and
**record the decision**.

`Legacy/PriceEngine.cs` and `Shop/Reports/SalesReport.cs` are given: do not change them. The
report still uses the engine; migrating it is next quarter's work.

## What the engine does

| Category | Price of a line (`base = unit × quantity`, in cents) |
| --- | --- |
| `BK` books | members get 5 % off the base; from 10 items, 10 % off (after the member discount) |
| `EL` electronics | from 3 items, 3 % off the base; then an eco fee of 150 cents **per item** |
| `GR` grocery | a base under 1000 cents gets 300 cents of handling; then members get 10 % off (the handling included) |

Every percentage is `cents * percent / 100` in `long` arithmetic, rounded down at each step. A
quantity below 1 or a unit price below 0 throws `ArgumentException`.

## The target design

| Where | What it holds |
| --- | --- |
| `Shop/Pricing/Api` | `Category`, an enum: `Books`, `Electronics`, `Grocery`; `PriceRequest`, a **record** `(Category Category, long UnitPriceCents, int Quantity, bool Member)`; the port `IPricing`: `long PriceCents(PriceRequest request)` |
| `Shop/Pricing/Legacy` | `LegacyPricing(PriceEngine engine)` provides the port: the only adapter that speaks the engine's codes |
| `Shop/Pricing/Modern` | `ModernPricing()` provides the port with the same results **to the cent**, and refuses the same bad lines |
| `Shop/Pricing/Migration` | `Mode`, an enum: `Legacy`, `Shadow`, `Modern`; `Mismatch`, a **record** `(PriceRequest Request, long LegacyCents, string Modern)`; `StranglerPricing(IPricing legacy, IPricing modern)`, which implements the port too |
| `Shop/Carts` | `CartLine`, a **record** `(string Sku, Category Category, long UnitPriceCents, int Quantity)`; `Checkout(IPricing pricing)` with `long TotalCents(IEnumerable<CartLine> lines, bool member)`: one request per line |
| `Shop/App.cs` | the composition root: the **record** `App(Checkout Checkout, StranglerPricing Pricing, SalesReport Report)` with `static App Create()`. It wires legacy and modern into the strangler |

### The strangler

- `ModeOf(category)`: every category starts on `Legacy`.
- `PriceCents(request)` follows the category's mode:
  - **legacy**: only the legacy pricing answers; the modern one is not called;
  - **shadow**: the legacy pricing answers, and then the modern one is asked the same question.
    When its price differs, or it throws an exception, the strangler logs a `Mismatch` whose
    `Modern` is the price as text (`"1234"`) or `"error: <message>"`, and still returns the
    legacy price. A modern failure must never fail the customer. When the legacy pricing
    throws, the exception goes to the caller and the modern one is not asked;
  - **modern**: only the modern pricing answers.
- `Route(category, mode)`: legacy and shadow are always allowed (rolling back is a
  configuration change). Entering shadow from another mode starts a **new shadow run** for that
  category; routing to shadow again while in it changes nothing. Modern is allowed only while
  the category is in shadow and its current run has compared **at least 3** prices with **no**
  mismatch; otherwise `InvalidOperationException("Books needs a clean shadow run first")` (with
  the category) and nothing changes.
- The property `Mismatches`: every mismatch so far, oldest first, as a copy.

### The fitness functions

`ArchitectureRules.Violations(graph)` takes the graph of `ClassGraph.Scan` and returns the list
of violations of three rules, in ordinal order. The **root** is the types of the namespace
`Dojo.Shop` itself (`App`), not of the namespaces below it. A namespace holds its own types and
those of the namespaces below it: `Dojo.Legacy` does not hold `Dojo.LegacyTools.Codes`.

| Rule | Violation, one per type and forbidden target |
| --- | --- |
| only the legacy adapter (and the root) uses the engine | `"legacy: <type> -> <target>"` for a type outside `Dojo.Shop.Pricing.Legacy` and the root that uses a type of `Dojo.Legacy` |
| the new code does not lean on the old | `"modern: <type> -> <target>"` for a type of `Dojo.Shop.Pricing.Modern` that uses one of `Dojo.Shop.Pricing.Legacy` or `Dojo.Shop.Pricing.Migration` |
| callers use the port | `"api: <type> -> <target>"` for a type outside `Dojo.Shop.Pricing` and the root that uses a type of `Dojo.Shop.Pricing` outside `Dojo.Shop.Pricing.Api` |

`SuiteTest` ratchets the shop against `fitness-baseline.txt`: a violation that is not in the
baseline fails the build, and a baseline line that is no longer a violation must be removed.
The baseline you are given lists today's two violations. When the checkout stops using the
engine, its line has to go; the report's line stays.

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

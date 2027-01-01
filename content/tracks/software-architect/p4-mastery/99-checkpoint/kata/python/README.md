# Strangle the Pricing Engine (Python, final exam)

The shop prices every cart line with `legacy.price_engine.PriceEngine`, written in 2009: string
codes for categories (`"BK"`, `"EL"`, `"GR"`) and customers (`"M"`, `"G"`), magic numbers, and
integer rounding that every invoice since depends on. `Checkout` calls it directly. Nobody
dares to touch it, and a rewrite in one go would have to be right on its first day.

You migrate it **incrementally**, the way the whole track has taught: put pricing behind a port
(branch by abstraction), grow a modern implementation next to the old one, route each category
through a **strangler** that can run both in parallel, and cut a category over only when the
parallel run is clean. Then guard the new shape with **fitness functions and a ratchet**, and
**record the decision**.

`legacy/price_engine.py` and `shop/reports.py` are given: do not change them. The report still
uses the engine; migrating it is next quarter's work.

## What the engine does

| Category | Price of a line (`base = unit × quantity`, in cents) |
| --- | --- |
| `BK` books | members get 5 % off the base; from 10 items, 10 % off (after the member discount) |
| `EL` electronics | from 3 items, 3 % off the base; then an eco fee of 150 cents **per item** |
| `GR` grocery | a base under 1000 cents gets 300 cents of handling; then members get 10 % off (the handling included) |

Every percentage is `cents * percent // 100`, rounded down at each step. A quantity below 1 or
a unit price below 0 raises `ValueError`.

## The target design

| Where | What it holds |
| --- | --- |
| `shop/pricing/api.py` | `Category`, a `StrEnum`: `BOOKS`, `ELECTRONICS`, `GROCERY` (`"books"`, ...); `PriceRequest(category, unit_price_cents, quantity, member)`, a frozen dataclass; the port `Pricing`, a `Protocol`: `price_cents(request) -> int` |
| `shop/pricing/legacy.py` | `LegacyPricing(engine)` provides the port: the only adapter that speaks the engine's codes |
| `shop/pricing/modern.py` | `ModernPricing()` provides the port with the same results **to the cent**, and refuses the same bad lines |
| `shop/pricing/strangler.py` | `Mode`, an enum: `LEGACY`, `SHADOW`, `MODERN`; `Mismatch(request, legacy_cents, modern)`, a frozen dataclass; `StranglerPricing(legacy, modern)`, which provides the port too |
| `shop/checkout.py` | `CartLine(sku, category, unit_price_cents, quantity)`, a frozen dataclass, with a `Category`; `Checkout(pricing)` with `total_cents(lines, member) -> int`: one request per line |
| `shop/app.py` | the composition root: `Shop(checkout, pricing, report)`, a frozen dataclass, and `create() -> Shop`. It wires legacy and modern into the strangler |

### The strangler

- `mode(category)`: every category starts on `LEGACY`.
- `price_cents(request)` follows the category's mode:
  - **legacy**: only the legacy pricing answers; the modern one is not called;
  - **shadow**: the legacy pricing answers, and then the modern one is asked the same question.
    When its price differs, or it raises an exception, the strangler logs a `Mismatch` whose
    `modern` is the price as text (`"1234"`) or `"error: <message>"`, and still returns the
    legacy price. A modern failure must never fail the customer. When the legacy pricing
    raises, the exception goes to the caller and the modern one is not asked;
  - **modern**: only the modern pricing answers.
- `route(category, mode)`: legacy and shadow are always allowed (rolling back is a
  configuration change). Entering shadow from another mode starts a **new shadow run** for that
  category; routing to shadow again while in it changes nothing. Modern is allowed only while
  the category is in shadow and its current run has compared **at least 3** prices with **no**
  mismatch; otherwise `RuntimeError("books needs a clean shadow run first")` (with the
  category) and nothing changes.
- The property `mismatches`: every mismatch so far, oldest first, as a copy.

### The fitness functions

`violations(graph)` in `fitness/architecture_rules.py` takes the graph of `import_graph.scan`
and returns the sorted list of violations of three rules. The **root** is the module
`shop.app`. A package holds the module of its name and every module below it:
`shop.pricing.legacy` holds `shop.pricing.legacy` and `shop.pricing.legacy.codes`, but not
`shop.pricing.legacy_tools`.

| Rule | Violation, one per module and forbidden target |
| --- | --- |
| only the legacy adapter (and the root) uses the engine | `"legacy: <module> -> <target>"` for a module outside `shop.pricing.legacy` and the root that imports a module of `legacy` |
| the new code does not lean on the old | `"modern: <module> -> <target>"` for a module of `shop.pricing.modern` that imports one of `shop.pricing.legacy` or `shop.pricing.strangler` |
| callers use the port | `"api: <module> -> <target>"` for a module outside `shop.pricing` and the root that imports a module of `shop.pricing` outside `shop.pricing.api` |

`tests/test_suite.py` ratchets the shop against `fitness-baseline.txt`: a violation that is not
in the baseline fails the build, and a baseline line that is no longer a violation must be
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

The visible tests describe the target design, so they do not run until it exists.

> Tip: this is the order of a real migration. Each step leaves the shop working: the port and
> the legacy adapter first (nothing changes for the customer), then the strangler on legacy,
> then the modern rules one category at a time, checked in shadow.

# Quote Pipeline (Python)

`QuoteService.quote` takes seven positional parameters (two booleans that are easy to swap),
applies five pricing rules in one method in a fixed order, then calls the audit log and the
sales mail directly. A new rule, a new order of rules, or a new party interested in quotes
means editing this one method.

Use this phase's patterns together, the Python way:

- **named, validated requests**: a frozen dataclass whose fields are all keyword-only does
  the job a Builder does in Java (every value is named, defaults live in one place, and
  `__post_init__` validates);
- a **pipeline of steps** (a chain of responsibility where every link runs), each rule a plain
  function;
- the **Observer** pattern for whoever wants to hear about quotes, with subscriptions that can
  be closed (or used in a `with` block) and listeners that cannot break each other.

`QuoteService` keeps its old method for its callers and becomes a thin layer over the new
engine. The visible tests pin today's prices and pass before you start.

## The target design

| Module | What it holds |
| --- | --- |
| `quote_request.py` | `QuoteRequest`, a `@dataclass(frozen=True, kw_only=True)` with `customer`, `product`, `quantity=1`, `unit_cents=0`, `vip=False`, `coupon=None`, `express=False`; `__post_init__` raises `ValueError` with today's messages (`"customer is required"`, `"product is required"`, `"quantity must be at least 1"`, `"unit price cannot be negative"`) |
| `quote.py` | `Quote` as today, plus `adjusted(new_cents, adjustment)`: a copy with a new amount and one more adjustment |
| `pricing_steps.py` | `type PricingStep = Callable[[QuoteRequest, Quote], Quote]`: a step returns the quote unchanged when its rule does not apply. The functions `bulk_discount`, `vip_discount`, `coupon`, `express_shipping`, `tax`, and `standard()` with the five in today's order |
| `quote_engine.py` | `type QuoteListener = Callable[[QuoteRequest, Quote], None]`; `Subscription` with `close()`, also a context manager; `QuoteEngine(steps)` with `quote(request)` (starts from `quantity * unit_cents` with no adjustments, applies the steps in order, then tells each listener), `subscribe(listener) -> Subscription` and the property `failed_notifications` |

The rules, as today: bulk (quantity ≥ 10) takes 5 % off, VIP 10 % off (each
`cents * p // 100`), coupon `SAVE5` takes 500 cents off but never below 0, express adds 1500,
and tax adds `(cents * 23 + 50) // 100`. A listener that raises is counted in
`failed_notifications` and skipped: the quote and the other listeners carry on.

## What the grading tests check

- The request's defaults and validation, and that its fields are keyword-only; the standard
  steps price exactly like the old service.
- Each step alone; a step the grader writes can be inserted anywhere in the chain.
- Listeners hear every quote until their subscription is closed; a failing listener breaks
  nothing.
- The old `QuoteService` still writes the same audit entries and mails.
- `quote_engine.py` mentions no rule (`SAVE5`, `vip`, `23` ...) and no listener (`AuditLog`,
  `audit`, `mail` ...).

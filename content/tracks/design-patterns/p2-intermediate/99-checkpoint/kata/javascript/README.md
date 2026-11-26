# Quote Pipeline (TypeScript)

`QuoteService.quote` takes seven positional parameters (two booleans that are easy to swap),
applies five pricing rules in one method in a fixed order, then calls the audit log and the
sales mail directly. A new rule, a new order of rules, or a new party interested in quotes
means editing this one method.

Use this phase's patterns together, the TypeScript way:

- **named, validated requests**: a factory that takes an options object does the job a
  Builder does in Java (every value is named, defaults live in one place, it validates and
  returns a frozen object);
- a **pipeline of steps** (a chain of responsibility where every link runs), each rule a
  function;
- the **Observer** pattern for whoever wants to hear about quotes, with subscriptions that are
  `Disposable` (so `using` closes them) and listeners that cannot break each other.

`QuoteService` keeps its old method for its callers and becomes a thin layer over the new
engine. The visible tests pin today's prices and pass before you start.

## The target design

| Module | What it exports |
| --- | --- |
| `quoteRequest.ts` | `interface QuoteRequest` (all `readonly`) and `quoteRequest(fields)`: `customer` and `product` required, defaults `quantity: 1`, `unitCents: 0`, `vip: false`, `coupon: null`, `express: false`; throws a `RangeError` with today's messages; returns a frozen object |
| `quote.ts` | `interface Quote` as today, plus `adjusted(quote, newCents, adjustment)`: a copy with a new amount and one more adjustment |
| `pricingSteps.ts` | `type PricingStep = (request, quote) => Quote`: a step returns the same quote when its rule does not apply. `bulkDiscount`, `vipDiscount`, `coupon`, `expressShipping`, `tax`, and `standard()` with the five in today's order |
| `quoteEngine.ts` | `type QuoteListener = (request, quote) => void`; `interface Subscription extends Disposable { close(): void }`; `new QuoteEngine(steps)` with `quote(request)` (starts from `quantity * unitCents` with no adjustments, applies the steps in order, then tells each listener), `subscribe(listener): Subscription` and `failedNotifications()` |

The rules, as today: bulk (quantity ≥ 10) takes 5 % off, VIP 10 % off (each
`Math.floor(cents * p / 100)`), coupon `SAVE5` takes 500 cents off but never below 0, express
adds 1500, and tax adds `Math.floor((cents * 23 + 50) / 100)`. A listener that throws is
counted in `failedNotifications()` and skipped: the quote and the other listeners carry on.

## What the grading tests check

- The request's defaults, validation and freezing; the standard steps price exactly like the
  old service.
- Each step alone; a step the grader writes can be inserted anywhere in the chain.
- Listeners hear every quote until their subscription is closed or disposed; a failing
  listener breaks nothing.
- The old `QuoteService` still writes the same audit entries and mails.
- `quoteEngine.ts` mentions no rule (`SAVE5`, `vip`, `23` ...) and no listener (`AuditLog`,
  `audit`, `mail` ...).

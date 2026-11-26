# Quote Pipeline (Go)

`QuoteService.Quote` takes seven positional parameters (two booleans that are easy to swap),
applies five pricing rules in one method in a fixed order, then calls the audit log and the
sales mail directly. A new rule, a new order of rules, or a new party interested in quotes
means editing this one method.

Use this phase's patterns together, the Go way:

- **functional options** for the request, Go's builder: `NewQuoteRequest("cy", "desk",
  WithQuantity(12), VIP(), WithCoupon("SAVE5"))` names every value, keeps the defaults in one
  place and validates;
- a **pipeline of steps** (a chain of responsibility where every link runs), each rule a
  `PricingStep` function;
- the **Observer** pattern for whoever wants to hear about quotes: `Subscribe` returns the
  function that unsubscribes (as `context.WithCancel` does), and a listener that panics breaks
  nobody.

`QuoteService` keeps its old method for its callers and becomes a thin layer over the new
engine. The visible tests pin today's prices and pass before you start.

## The target design

| File | What it holds |
| --- | --- |
| `request.go` | `QuoteRequest` (a plain struct), `type Option func(*QuoteRequest)` with `WithQuantity`, `WithUnitCents`, `VIP`, `WithCoupon` and `Express`, and `NewQuoteRequest(customer, product, options...) (QuoteRequest, error)`: quantity 1 by default; errors with today's messages (`customer is required` ...) |
| `quote.go` | `Quote` as today, plus `Adjusted(newCents, adjustment) Quote`: a copy with a new amount and one more adjustment, never sharing the old slice's array |
| `steps.go` | `type PricingStep func(QuoteRequest, Quote) Quote`: a step returns the quote unchanged when its rule does not apply. `BulkDiscount`, `VIPDiscount`, `Coupon`, `ExpressShipping`, `Tax`, and `Standard()` with the five in today's order |
| `engine.go` | `type QuoteListener func(QuoteRequest, Quote)`; `NewQuoteEngine(steps) *QuoteEngine` with `Quote(request)` (starts from `Quantity * UnitCents` with no adjustments, applies the steps in order, then tells each listener), `Subscribe(listener) (unsubscribe func())` and `FailedNotifications()` |

The rules, as today: bulk (quantity ≥ 10) takes 5 % off, VIP 10 % off (each `cents * p / 100`),
coupon `SAVE5` takes 500 cents off but never below 0, express adds 1500, and tax adds
`(cents*23 + 50) / 100`. A listener that panics is recovered, counted in
`FailedNotifications()` and skipped: the quote and the other listeners carry on.

## What the grading tests check

- The request's defaults and validation; the standard steps price exactly like the old
  service.
- Each step alone; `Adjusted` copies; a step the grader writes can be inserted anywhere in the
  chain.
- Listeners hear every quote until they unsubscribe (calling it twice is fine); a panicking
  listener breaks nothing.
- The old `QuoteService` still writes the same audit entries and mails.
- `engine.go` has no identifier about a rule or a listener (`vip`, `coupon`, `audit`, `mail`
  ...) and no rule's number or code (`23`, `100_000`, `SAVE5`).
- `go vet` and `gofmt` are happy.

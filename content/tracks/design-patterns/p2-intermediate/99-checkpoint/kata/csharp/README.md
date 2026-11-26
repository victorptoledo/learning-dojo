# Quote Pipeline (C#)

`QuoteService.Quote` takes seven positional parameters (two booleans that are easy to swap),
applies five pricing rules in one method in a fixed order, then calls the audit log and the
sales mail directly. A new rule, a new order of rules, or a new party interested in quotes
means editing this one method.

Use this phase's patterns together:

- a **Builder** for the request, so every value is named and validated in one place (C# could
  also use `required init` properties; the builder keeps validation at run time, in one
  constructor);
- a **pipeline of steps** (a chain of responsibility where every link runs), each rule a
  `PricingStep` delegate;
- the **Observer** pattern for whoever wants to hear about quotes, with subscriptions that are
  `IDisposable` (so `using` closes them) and listeners that cannot break each other.

`QuoteService` keeps its old method for its callers and becomes a thin layer over the new
engine. The visible tests pin today's prices and pass before you start.

## The target design

| Type | What it does |
| --- | --- |
| `sealed record QuoteRequest` | one constructor `(customer, product, quantity, unitCents, vip, coupon, express)` that validates with today's messages (`ArgumentException`); `static Builder NewBuilder()` with one method per value and `Build()`. Defaults: quantity 1, unit price 0, no VIP, no coupon (`null`), no express. |
| `sealed record Quote(Customer, Cents, Adjustments)` | as today, plus `Quote Adjusted(long newCents, string adjustment)`: a copy with a new amount and one more adjustment |
| `delegate Quote PricingStep(QuoteRequest request, Quote quote)` | returns the same quote when its rule does not apply |
| `static class PricingSteps` | `BulkDiscount`, `VipDiscount`, `Coupon`, `ExpressShipping`, `Tax` (static methods with the delegate's shape) and `IReadOnlyList<PricingStep> Standard()` with the five in today's order |
| `delegate void QuoteListener(QuoteRequest request, Quote quote)` | the observer |
| `sealed class QuoteEngine` | `QuoteEngine(IEnumerable<PricingStep> steps)`; `Quote Quote(QuoteRequest)` starts from `Quantity * UnitCents` with no adjustments, applies the steps in order, then tells each listener; `IDisposable Subscribe(QuoteListener)`; `int FailedNotifications` |

The rules, as today: bulk (quantity ≥ 10) takes 5 % off, VIP 10 % off (each `cents * p / 100`
rounded down), coupon `SAVE5` takes 500 cents off but never below 0, express adds 1500, and
tax adds `(cents * 23 + 50) / 100`. A listener that throws is counted in
`FailedNotifications` and skipped: the quote and the other listeners carry on.

## What the grading tests check

- Builder defaults and validation; the standard steps price exactly like the old service.
- Each step alone; a step the grader writes can be inserted anywhere in the chain.
- Listeners hear every quote until their subscription is disposed; a failing listener breaks
  nothing.
- The old `QuoteService` still writes the same audit entries and mails.
- `QuoteEngine.cs` mentions no rule (`SAVE5`, `vip`, `23` ...) and no listener (`AuditLog`,
  `audit`, `mail` ...); `PricingStep` and `QuoteListener` are delegates.

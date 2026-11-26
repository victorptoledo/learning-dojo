# Payment Gateway (Go)

`CheckoutService.Pay` takes payments through `LegacyPayClient`, the provider's 2011 SDK. It
converts cents to the SDK's `"12.50"` strings, reads its status codes, retries when the
provider is busy and counts successes and failures, all in one method. You cannot reuse the
retry for another provider, meter without retrying, or test checkout without the SDK.

Refactor it with two structural patterns:

- an **Adapter** that makes the SDK look like an interface in our own terms, and
- **Decorators** that add retrying and metering by wrapping any gateway behind the same
  interface, so they can be stacked in any order.

`legacy.go` is a library: do not change it.

## The target design

| File | What it holds |
| --- | --- |
| `gateway.go` | `type PaymentGateway interface { Charge(payment Payment) (Receipt, error) }`; errors wrap `ErrDeclined` or `ErrUnavailable`. Also `type GatewayFunc func(Payment) (Receipt, error)` with a `Charge` method, so a function is a gateway. |
| `adapter.go` | `type LegacySDK interface { Submit(account, amount, currencyCode string) int; LastReference() string }` (the part of the SDK it needs, so tests pass a fake) and `NewLegacyPayAdapter(client LegacySDK) *LegacyPayAdapter`. Sends the amount as `"25.99"` (2599 cents); `StatusOK` gives `Receipt{client.LastReference(), cents}`, `StatusDeclined` an error wrapping `ErrDeclined`, `StatusBusy` (or any other code) one wrapping `ErrUnavailable`. |
| `retrying.go` | `NewRetryingGateway(inner PaymentGateway, maxAttempts int) (*RetryingGateway, error)`; tries up to `maxAttempts` times while the error is `ErrUnavailable` (`errors.Is`), then returns the last error. Never retries a decline. `maxAttempts < 1` is an error. |
| `metered.go` | `NewMeteredGateway(inner PaymentGateway) *MeteredGateway`; `Successes()` and `Failures()` count calls that returned a receipt or an error (returned unchanged) |
| `checkout.go` | `NewCheckoutService(gateway PaymentGateway) *CheckoutService`; `Pay(payment)` returns `ErrInvalidAmount` for amounts `<= 0`, otherwise delegates |

The counters move from `CheckoutService` to `MeteredGateway`. Where you put the meter now
matters, and that is the point: outside the retries it counts payments, inside it counts
attempts.

## What the grading tests check

- The adapter's translation of amounts and status codes, with the grader's own fake SDK.
- Retries stop at the first success or the last attempt, and a decline is tried once.
- Decorators wrap any gateway, a `GatewayFunc` included, and each other; both orders of meter
  and retry give the counts above.
- `CheckoutService` has one field, a `PaymentGateway`; the three wrappers implement it; and
  `checkout.go`, `retrying.go` and `metered.go` never mention `LegacyPay...` or the `Status...`
  codes.
- `go vet` and `gofmt` are happy.

The visible tests in `checkout_test.go` describe the target design, so they do not compile
until the new types exist.

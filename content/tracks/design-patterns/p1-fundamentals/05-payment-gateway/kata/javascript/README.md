# Payment Gateway (TypeScript)

`CheckoutService.pay` takes payments through `LegacyPayClient`, the provider's 2011 SDK. It
converts cents to the SDK's `"12.50"` strings, reads its status codes, retries when the
provider is busy and counts successes and failures, all in one method. You cannot reuse the
retry for another provider, meter without retrying, or test checkout without the SDK.

Refactor it with two structural patterns:

- an **Adapter** that makes the SDK look like an interface in our own terms, and
- **Decorators** that add retrying and metering by wrapping any gateway behind the same
  interface, so they can be stacked in any order.

`legacyPayClient.ts` is a library: do not change it.

## The target design

| Module | What it exports |
| --- | --- |
| `paymentGateway.ts` | `interface PaymentGateway { charge(payment: Payment): Receipt }`; it throws a `PaymentDeclinedError` or a `GatewayUnavailableError` |
| `legacyPayAdapter.ts` | `class LegacyPayAdapter implements PaymentGateway`, built with a `LegacyPayClient`. Sends the amount as `"25.99"` (2599 cents) with the account and currency; `OK` gives `{ reference: client.lastReference(), cents }`, `DECLINED` throws `PaymentDeclinedError`, `BUSY` (or any other code) throws `GatewayUnavailableError`. |
| `retryingGateway.ts` | `class RetryingGateway implements PaymentGateway`, `new RetryingGateway(inner, maxAttempts)`; tries up to `maxAttempts` times while `inner` throws `GatewayUnavailableError`, then rethrows the last one. Never retries a decline. `maxAttempts < 1` throws a `RangeError`. |
| `meteredGateway.ts` | `class MeteredGateway implements PaymentGateway`, `new MeteredGateway(inner)`; `successes()` and `failures()` count calls that returned or threw (anything, rethrown unchanged) |
| `checkoutService.ts` | `new CheckoutService(gateway)`; `pay(payment)` refuses amounts `<= 0` with a `RangeError`, otherwise delegates |

The counters move from `CheckoutService` to `MeteredGateway`. Where you put the meter now
matters, and that is the point: outside the retries it counts payments, inside it counts
attempts.

```ts
const gateway = new MeteredGateway(new RetryingGateway(new LegacyPayAdapter(new LegacyPayClient()), 3));
const checkout = new CheckoutService(gateway);
```

## What the grading tests check

- The adapter's translation of amounts and status codes, with the grader's own fake SDK.
- Retries stop at the first success or the last attempt, and a decline is tried once.
- Decorators wrap any object with a `charge` method and each other; both orders of meter and
  retry give the counts above.
- `CheckoutService` holds only the gateway it is given, the three wrappers `implements
  PaymentGateway`, and only `legacyPayAdapter.ts` mentions `LegacyPayClient`.

The visible tests describe the target design, so they do not type-check until the new
modules exist.

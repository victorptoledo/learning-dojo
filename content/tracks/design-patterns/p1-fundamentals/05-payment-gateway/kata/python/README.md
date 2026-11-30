# Payment Gateway (Python)

`CheckoutService.pay` takes payments through `LegacyPayClient`, the provider's 2011 SDK. It
converts cents to the SDK's `"12.50"` strings, reads its status codes, retries when the
provider is busy and counts successes and failures, all in one method. You cannot reuse the
retry for another provider, meter without retrying, or test checkout without the SDK.

Refactor it with two structural patterns:

- an **Adapter** that makes the SDK look like an interface in our own terms, and
- **Decorators** that add retrying and metering by wrapping any gateway behind the same
  interface, so they can be stacked in any order.

`legacy_pay_client.py` is a library: do not change it.

## The target design

| Module | What it holds |
| --- | --- |
| `payment_gateway.py` | `PaymentGateway`, a `@runtime_checkable` `Protocol` with `charge(payment) -> Receipt`; it raises `PaymentDeclined` or `GatewayUnavailable` |
| `legacy_pay_adapter.py` | `LegacyPayAdapter(client)`. Sends the amount as `"25.99"` (2599 cents) with the account and currency; `OK` gives `Receipt(client.last_reference(), cents)`, `DECLINED` raises `PaymentDeclined`, `BUSY` (or any other code) raises `GatewayUnavailable`. |
| `retrying_gateway.py` | `RetryingGateway(inner, max_attempts)`; tries up to `max_attempts` times while `inner` raises `GatewayUnavailable`, then re-raises the last one. Never retries a decline. `max_attempts < 1` raises `ValueError`. |
| `metered_gateway.py` | `MeteredGateway(inner)`; the read-only properties `successes` and `failures` count calls that returned or raised (any exception, re-raised unchanged) |
| `checkout_service.py` | `CheckoutService(gateway)`; `pay(payment)` refuses amounts `<= 0` with `ValueError`, otherwise delegates |

The counters move from `CheckoutService` to `MeteredGateway`. Where you put the meter now
matters, and that is the point: outside the retries it counts payments, inside it counts
attempts.

```python
gateway = MeteredGateway(RetryingGateway(LegacyPayAdapter(LegacyPayClient()), 3))
checkout = CheckoutService(gateway)
```

## What the grading tests check

- The adapter's translation of amounts and status codes, with the grader's own fake SDK.
- Retries stop at the first success or the last attempt, and a decline is tried once.
- Decorators wrap any gateway and each other; both orders of meter and retry give the counts
  above.
- `CheckoutService` holds only the gateway it is given, the three wrappers satisfy
  `PaymentGateway`, and only `legacy_pay_adapter.py` mentions `LegacyPayClient`.

The visible tests describe the target design, so they fail to import until the new modules
exist.

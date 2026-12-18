Write `PlaceOrderSaga(inventory, payments, shipping, maxAttempts)`, an orchestrated saga. It
uses `Services` from the starter; a step fails by throwing `StepFailed`, retryable or not.

`run(order)` returns `Result(outcome, log)`:

1. The order must be CONFIRMED (`IllegalStateException`); `maxAttempts` below 1 is refused by
   the constructor (`IllegalArgumentException`).
2. Steps in order: `reserve` (`inventory.reserve(id, lines)`), `charge`
   (`payments.charge(id, total)`), `ship`. A retryable failure is tried again, up to
   `maxAttempts` in all; the log says `charge retry: timeout` for each retry, then `charge ok`
   or `charge failed: <message>`.
3. All done: `order.markShipped()`, outcome `COMPLETED`.
4. A step failed: run the **compensations** of the steps that succeeded, newest first
   (`refund` the charge id, `release` the reservation id), with the same retries and log lines.
   If all of them succeed, cancel the order with `saga: <step> failed: <message>`; outcome
   `COMPENSATED`.
5. A compensation that still fails is not given up silently: carry on with the others, leave
   the order as it is, add its id to `deadLetters()`, outcome `STUCK`.

Running a saga again for the same order id returns the first result without calling any service.

> [!TIP]
> Compensations are not rollbacks: a refund is a new action that the customer sees. That is
> why each one needs retries, and why a person has to look at what lands in the dead letters.

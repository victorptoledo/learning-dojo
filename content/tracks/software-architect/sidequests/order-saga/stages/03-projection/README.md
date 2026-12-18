Write `OrderSummaries`, the read side of CQRS: a view the aggregate cannot answer cheaply
("open orders of a customer"), built only from the log.

| Member | Does |
| --- | --- |
| `handle(storedEvent)` | applies one event; one at or before `checkpoint()` was already applied and is ignored (**idempotent consumer**); one after `checkpoint + 1` is an `IllegalStateException` `"gap: expected position 2, got 3"` |
| `checkpoint()` | the position of the last event applied (0 at first) |
| `applied` | a public `int` counting events actually applied |
| `catchUp(store)` | handles everything after the checkpoint |
| `summary(orderId)` | `Summary(orderId, customer, status, items, total)`, or `null` |
| `openOrders(customer)` | its DRAFT and CONFIRMED summaries, by order id |
| `revenue()` | shipped totals: currency → cents |

`status` is the status name. While a draft, `items` (the sum of quantities) and `total` follow
the lines, `null` with none; from confirmation on, `total` is the confirmed total. A new instance
caught up from scratch must end up equal to one fed event by event.

# Design an Aggregate (Python)

`orders.order.Order` is anemic: public attributes for everything, a live list of lines anyone
can edit, a total that callers must remember to update, and a whole `Customer` inside.
`OrderService` checks some rules in some methods.

Rewrite it as an aggregate, in the package `orders`.

## The target design

| Module | What it is |
| --- | --- |
| `money.py` | `Money`, a frozen dataclass `(cents, currency)`: cents ≥ 0 and a currency of three capital letters, or `ValueError`; `a + b` (same currency, or `ValueError`), `price * quantity` and the class method `Money.zero(currency)` |
| `ids.py` | `OrderId` and `CustomerId`, frozen dataclasses `(value)`, not blank, or `ValueError` |
| `order_line.py` | `OrderLine`, a frozen dataclass `(sku, quantity, unit_price)` with a property `total` |
| `events.py` | the frozen dataclasses `OrderSubmitted(order_id, customer_id, total)` and `OrderCancelled(order_id, reason)`, and `DomainEvent`, their union |
| `order.py` | `Order`, the aggregate root, and `OrderStatus`, an enum: `DRAFT`, `SUBMITTED`, `CANCELLED` |
| `order_repository.py` | `OrderRepository`, in memory: `save(order)`, `find(order_id) -> Order \| None` |
| `order_service.py` | `OrderService(orders, publish)`, where `publish` is called with each event |

`Order`:

- `Order(id, customer_id, currency)` starts a draft; the read-only properties are `id`,
  `customer_id`, `currency`, `status`, `lines` (a tuple) and `total`. The total is the sum of
  the lines (zero in the order's currency when empty).
- `add_line(sku, quantity, unit_price)`: only while a draft (`RuntimeError`
  `"order is <status>"`); quantity ≥ 1 and the order's currency (`ValueError`). The same sku
  again adds to its quantity, but only at the same unit price (`ValueError`
  `"price changed for <sku>"`). At most 10 different skus (`RuntimeError`
  `"an order has at most 10 lines"`). The total may not go above 1,000,000 cents
  (`RuntimeError` `"order total above limit"`). A refused command changes **nothing**.
- `remove_line(sku)`: only while a draft; an unknown sku is a `ValueError`.
- `submit()`: only while a draft, and not when empty (`RuntimeError`
  `"an empty order cannot be submitted"`); records `OrderSubmitted` with the total.
- `cancel(reason)`: from draft or submitted (else `RuntimeError`); records `OrderCancelled`.
- `pull_events()` returns the events recorded since the last call, oldest first, and forgets
  them.

`OrderService` has `create(order_id, customer_id, currency) -> OrderId` (taking plain strings),
`add_line(id, sku, quantity, unit_price)`, `submit(id)` and `cancel(id, reason)`: each loads
the order (unknown: `ValueError`), calls it, saves it, and passes its pulled events to the
publisher. `Customer` stays a separate aggregate that `Order` no longer holds.

## What the grading tests check

- The structure: nothing public on `Order` can be assigned, and `lines` cannot be used to
  change the order.
- The value objects validate themselves and are equal by value.
- Every invariant above, including that refused commands leave lines, total, status and events
  unchanged.
- The events, through the service and the publisher.

The visible tests describe the target design, so they do not run until it exists.

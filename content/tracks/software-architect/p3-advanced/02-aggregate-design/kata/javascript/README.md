# Design an Aggregate (TypeScript)

`Order` in `orders/order.ts` is anemic: public fields for everything, a live list of lines
anyone can edit, a total that callers must remember to update, and a whole `Customer` inside.
`OrderService` checks some rules in some methods.

Rewrite it as an aggregate, in the folder `orders/`.

## The target design

| File | What it is |
| --- | --- |
| `money.ts` | the class `Money`, immutable: `new Money(cents, currency)` with a whole number of cents ≥ 0 and a currency of three capital letters, or `RangeError`; `plus(other)` (same currency, or `RangeError`), `times(factor)`, `static zero(currency)` |
| `ids.ts` | the branded string types `OrderId` and `CustomerId`, made by `orderId(value)` and `customerId(value)`: not blank, or `RangeError`. A plain string, or the other id, does not compile in their place |
| `orderLine.ts` | `OrderLine`, a readonly interface: `sku`, `quantity`, `unitPrice` |
| `events.ts` | `DomainEvent`, a union told apart by `type`: `{ type: "OrderSubmitted", orderId, customerId, total }` or `{ type: "OrderCancelled", orderId, reason }` |
| `order.ts` | `Order`, the aggregate root, and `OrderStatus`: `"draft"`, `"submitted"` or `"cancelled"` |
| `orderRepository.ts` | `OrderRepository`, in memory: `save(order)`, `find(id): Order \| undefined` |
| `orderService.ts` | `new OrderService(orders, publish)`, where `publish` is called with each event |

`Order`:

- `new Order(id, customerId, currency)` starts a draft; the getters are `id`, `customerId`,
  `currency`, `status`, `lines` (a copy) and `total`. The total is the sum of the lines (zero
  in the order's currency when empty).
- `addLine(sku, quantity, unitPrice)`: only while a draft (`Error` `"order is <status>"`);
  quantity ≥ 1 and the order's currency (`RangeError`). The same sku again adds to its
  quantity, but only at the same unit price (`RangeError` `"price changed for <sku>"`). At most
  10 different skus (`Error` `"an order has at most 10 lines"`). The total may not go above
  1,000,000 cents (`Error` `"order total above limit"`). A refused command changes **nothing**.
- `removeLine(sku)`: only while a draft; an unknown sku is a `RangeError`.
- `submit()`: only while a draft, and not when empty (`Error`
  `"an empty order cannot be submitted"`); records `OrderSubmitted` with the total.
- `cancel(reason)`: from draft or submitted (else `Error`); records `OrderCancelled`.
- `pullEvents()` returns the events recorded since the last call, oldest first, and forgets
  them.

`OrderService` has `create(id, customer, currency): OrderId` (taking plain strings),
`addLine(id, sku, quantity, unitPrice)`, `submit(id)` and `cancel(id, reason)`: each loads the
order (unknown: `RangeError`), calls it, saves it, and passes its pulled events to the
publisher. `Customer` stays a separate aggregate that `Order` no longer holds.

## What the grading tests check

- The structure: nothing public on `Order` can be assigned, and `lines` cannot be used to
  change the order.
- The value objects validate themselves and are equal by value.
- Every invariant above, including that refused commands leave lines, total, status and events
  unchanged.
- The events, through the service and the publisher.

The visible tests describe the target design, so they do not compile until it exists.

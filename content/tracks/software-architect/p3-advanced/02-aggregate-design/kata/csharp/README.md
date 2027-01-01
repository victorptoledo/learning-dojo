# Design an Aggregate (C#)

`Dojo.Orders.Order` is anemic: public setters for everything, a live list of lines anyone can
edit, a total that callers must remember to update, and a whole `Customer` inside.
`OrderService` checks some rules in some methods.

Rewrite it as an aggregate, in the namespace `Dojo.Orders`.

## The target design

| Type | What it is |
| --- | --- |
| `Money` | a **record** `(long Cents, string Currency)`: cents ≥ 0 and a currency of three capital letters, or `ArgumentException`; `a + b` (same currency, or `ArgumentException`), `price * quantity`, `static Money Zero(string currency)` |
| `OrderId`, `CustomerId` | **records** `(string Value)`, not blank, or `ArgumentException` |
| `OrderLine` | a **record** `(string Sku, int Quantity, Money UnitPrice)` with a property `Total` |
| `DomainEvent` | an abstract record; the sealed records `OrderSubmitted(OrderId, CustomerId, Money Total)` and `OrderCancelled(OrderId, string Reason)` extend it |
| `Order` | the aggregate root: a **sealed** class with no public setters; `OrderStatus` is an enum: `Draft`, `Submitted`, `Cancelled` |
| `OrderRepository` | in memory: `Save(Order)`, `Order? Find(OrderId id)` |
| `OrderService` | `OrderService(OrderRepository orders, Action<DomainEvent> publish)` |

`Order`:

- `new Order(id, customerId, currency)` starts a draft; the read-only properties are `Id`,
  `CustomerId`, `Currency`, `Status`, `Lines` (a copy) and `Total`. The total is the sum of the
  lines (zero in the order's currency when empty).
- `AddLine(sku, quantity, unitPrice)`: only while a draft (`InvalidOperationException`
  `"order is <status>"`); quantity ≥ 1 and the order's currency (`ArgumentException`). The same
  sku again adds to its quantity, but only at the same unit price (`ArgumentException`
  `"price changed for <sku>"`). At most 10 different skus (`InvalidOperationException`
  `"an order has at most 10 lines"`). The total may not go above 1,000,000 cents
  (`InvalidOperationException` `"order total above limit"`). A refused command changes
  **nothing**.
- `RemoveLine(sku)`: only while a draft; an unknown sku is an `ArgumentException`.
- `Submit()`: only while a draft, and not when empty (`InvalidOperationException`
  `"an empty order cannot be submitted"`); records `OrderSubmitted` with the total.
- `Cancel(reason)`: from draft or submitted (else `InvalidOperationException`); records
  `OrderCancelled`.
- `PullEvents()` returns the events recorded since the last call, oldest first, and forgets
  them.

`OrderService` has `OrderId Create(string orderId, string customerId, string currency)`,
`AddLine(id, sku, quantity, unitPrice)`, `Submit(id)` and `Cancel(id, reason)`: each loads the
order (unknown: `ArgumentException`), calls it, saves it, and passes its pulled events to the
publisher. `Customer` stays a separate aggregate that `Order` no longer holds.

## What the grading tests check

- The structure: `Order` is sealed, with no public setter and no `Customer` inside; `Lines`
  cannot be used to change the order.
- The value objects validate themselves and are equal by value.
- Every invariant above, including that refused commands leave lines, total, status and events
  unchanged.
- The events, through the service and the publisher.

The visible tests describe the target design, so they do not compile until it exists.

# Design an Aggregate (Go)

`orders.Order` is anemic: exported fields for everything, a live list of lines anyone can edit,
a total that callers must remember to update, and a whole `Customer` inside. `Service` checks
some rules in some methods.

Rewrite it as an aggregate, in the package `orders`.

## The target design

| Type | What it is |
| --- | --- |
| `Money` | a struct that only `NewMoney(cents int64, currency string) (Money, error)` fills in: cents ≥ 0 and a currency of three capital letters; methods `Cents()`, `Currency()`, `Plus(Money) (Money, error)` (same currency) and `Times(int) Money` |
| `OrderID`, `CustomerID` | string types, so that one cannot be passed for the other |
| `OrderLine` | a struct: `SKU`, `Quantity`, `UnitPrice` |
| `DomainEvent` | an interface that other packages cannot implement; the structs `OrderSubmitted{OrderID, CustomerID, Total}` and `OrderCancelled{OrderID, Reason}` do |
| `Order` | the aggregate root: a struct with no exported fields; `OrderStatus` has the constants `Draft`, `Submitted`, `Cancelled` |
| `Repository` | in memory, made by `NewRepository()`: `Save(*Order)`, `Find(OrderID) (*Order, bool)` |
| `Service` | `NewService(orders *Repository, publish func(DomainEvent))` |

`Order`:

- `NewOrder(id, customerID, currency) (*Order, error)` starts a draft and refuses blank ids and
  a bad currency; it has the methods `ID`, `CustomerID`, `Currency`, `Status`, `Lines` (a copy)
  and `Total`. The total is the sum of the lines (zero in the order's currency when empty).
- `AddLine(sku, quantity, unitPrice) error`: only while a draft (the error
  `"order is <status>"`); quantity ≥ 1 and the order's currency (otherwise an error). The same
  sku again adds to its quantity, but only at the same unit price (the error
  `"price changed for <sku>"`). At most 10 different skus (the error
  `"an order has at most 10 lines"`). The total may not go above 1,000,000 cents (the error
  `"order total above limit"`). A refused command changes **nothing**.
- `RemoveLine(sku) error`: only while a draft; an unknown sku is an error.
- `Submit() error`: only while a draft, and not when empty (the error
  `"an empty order cannot be submitted"`); records `OrderSubmitted` with the total.
- `Cancel(reason) error`: from draft or submitted (else an error); records `OrderCancelled`.
- `PullEvents() []DomainEvent` returns the events recorded since the last call, oldest first,
  and forgets them.

`Service` has `Create(id, customerID, currency)`, `AddLine(id, sku, quantity, unitPrice)`,
`Submit(id)` and `Cancel(id, reason)`, which all return an error: each loads the order
(unknown: an error), calls it, saves it, and passes its pulled events to the publisher.
`Customer` stays a separate aggregate that `Order` no longer holds.

## What the grading tests check

- The structure: `Order` has no exported field and no `Set...` method; `Lines()` cannot be used
  to change the order.
- The value objects validate themselves and are equal by value.
- Every invariant above, including that refused commands leave lines, total, status and events
  unchanged.
- The events, through the service and the publisher.

The visible tests describe the target design, so they do not compile until it exists.

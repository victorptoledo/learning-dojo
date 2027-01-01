# Checkpoint 2: Order Events with an Outbox (C#)

`Database` keeps its tables in memory but has real transactions:
`await db.TransactionAsync(async tables => ...)` commits what the lambda wrote when it
finishes, and keeps **nothing** of it when it throws. Transactions run one at a time. It is
written, and so are the records, the broker (`MessageBroker`, and a `FakeBroker` that can be
told to fail) and the problem details. You write `OrderService`, `OutboxRelay`,
`ShippingConsumer` and `OrdersApi.Build`.

## 1. Placing an order (`POST /orders` → `201 {"id": ...}`)

In **one transaction**, insert the order and an `OrderPlaced` event whose payload is exactly
this JSON (and valid JSON for any customer name):

```json
{"orderId":1,"customer":"ada","totalCents":500}
```

Then, still in the transaction, a customer named `blocked` is refused with
`OrderRefusedException` (422; it stands for any failure late in a real transaction):
**neither** the order nor the event may remain. Nothing is published here. A blank customer or
a total that is not positive is a 400.

## 2. The relay (`new OutboxRelay(db, broker, clock).PublishPendingAsync(batchSize)`)

- Reads up to that many **pending** events (not published, not dead) **in the order they were
  written**, publishes each to the broker, and saves it as published at the current time.
- On a broker failure: save the event as failed and **stop the run** (the next events must not
  overtake it). After `OutboxEvent.MaxAttempts` failures the event is **dead** and later runs
  skip it.
- Returns a `RelayResult`: how many were published, and whether the run stopped on a failure.

## 3. The consumer (`new ShippingConsumer(db).HandleAsync(eventId, type, payload)`)

Brokers deliver **at least once**, so the same event can arrive twice, even at the same time.
For an `OrderPlaced` event, insert **one** shipment for its `orderId` and return `true`; for a
duplicate return `false` and insert nothing. Insert the processed event id **in the same
transaction** as the shipment: the id is unique, so a duplicate fails with
`DuplicateEventException`, and that failure means "already processed". Events of other types
are not for this consumer: return `false`. A payload without an `orderId` is an error, and the
event must **not** count as processed.

> Tip: `JsonSerializer.Serialize(value, JsonSerializerOptions.Web)` writes JSON with camel-case
> names and no spaces. An event is immutable: `Published(at)` and `Failed()` return a changed
> copy for `tables.SaveEvent`. Catch `DuplicateEventException` **around** the transaction, so
> it is undone.

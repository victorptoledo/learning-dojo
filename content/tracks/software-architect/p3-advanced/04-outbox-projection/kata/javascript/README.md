# Outbox and Projection (TypeScript)

The folder `events/` has a tiny transactional `Database` (orders and an outbox) and a broker to
publish events to. `db.inTransaction((tx) => ...)` gives you working copies of both tables, and
commits them only if the function returns normally: an exception throws every change away.

`OrderService.place` publishes **inside** the transaction, before it has finished validating: a
refused order still reaches the broker, and a broker that is down makes the order fail.

`database.ts` and `messages.ts` are given: do not change them.

## Part 1: the outbox

`new OrderService(db)` (no broker any more):

- `place(orderId, customerId, amountCents)`: an amount below 1 or an order id that exists
  throws a `RangeError`. Otherwise, **in one transaction**, insert an `OrderRow` that is
  placed, and append an unsent `OutboxMessage` with an order-placed `Event` whose id is
  `evt-<order id>-placed`.
- `cancel(orderId)`: an unknown order throws a `RangeError`, an already cancelled one an
  `Error`. Otherwise, in one transaction, mark the row cancelled and append an order-cancelled
  `Event` with the id `evt-<order id>-cancelled` and the customer and the amount of the row.

## Part 2: the relay

`new OutboxRelay(db, broker)` with `relay(): number` publishes the unsent messages **in outbox
order**, marking each one sent right after the broker accepts it. When the broker throws, it
stops and returns how many it published; the next call starts again from the first unsent
message. A second call with nothing new publishes nothing.

## Part 3: the projection

`OrderSummaryProjection` builds a read model from events: `apply(event)` takes one in, and
`summary(customerId)` returns the `CustomerSummary` with the number of open orders and their
amount (zeros for a customer it has never seen). A placed order adds one open order and its
amount; a cancelled one removes them. An event whose id it has already applied is **ignored**,
because the relay delivers at least once.

## What the grading tests check

- Refused orders write nothing and publish nothing; placed and cancelled orders write the row
  and the outbox message together, and nothing reaches the broker before the relay runs.
- The relay: order, marking, a broker that fails half way, and resuming.
- The projection, with duplicates and cancellations, alone and fed by the relay through a
  broker that redelivers.

The visible test uses the new `new OrderService(db)`, so it does not compile until Part 1 is
done.

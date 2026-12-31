# Outbox and Projection (C#)

The namespace `Dojo.Events` has a tiny transactional `Database` (orders and an outbox) and a
broker to publish events to. `db.InTransaction(tx => ...)` gives you working copies of both
tables, and commits them only if the lambda returns normally: an exception throws every change
away.

`OrderService.Place` publishes **inside** the transaction, before it has finished validating: a
refused order still reaches the broker, and a broker that is down makes the order fail.

`Database.cs` and `Messages.cs` are given: do not change them.

## Part 1: the outbox

`OrderService(Database db)` (no broker any more):

- `Place(orderId, customerId, amountCents)`: an amount below 1 or an order id that exists
  throws an `ArgumentException`. Otherwise, **in one transaction**, insert an `OrderRow` that
  is placed, and append an unsent `OutboxMessage` with an order-placed `Event` whose id is
  `evt-<order id>-placed`.
- `Cancel(orderId)`: an unknown order throws an `ArgumentException`, an already cancelled one
  an `InvalidOperationException`. Otherwise, in one transaction, mark the row cancelled and
  append an order-cancelled `Event` with the id `evt-<order id>-cancelled` and the customer and
  the amount of the row.

## Part 2: the relay

`OutboxRelay(Database db, IBroker broker)` with `int Relay()` publishes the unsent messages
**in outbox order**, marking each one sent right after the broker accepts it. When the broker
throws, it stops and returns how many it published; the next call starts again from the first
unsent message. A second call with nothing new publishes nothing.

## Part 3: the projection

`OrderSummaryProjection` builds a read model from events: `Apply(event)` takes one in, and
`Summary(customerId)` returns the `CustomerSummary` with the number of open orders and their
amount (zeros for a customer it has never seen). A placed order adds one open order and its
amount; a cancelled one removes them. An event whose id it has already applied is **ignored**,
because the relay delivers at least once.

## What the grading tests check

- Refused orders write nothing and publish nothing; placed and cancelled orders write the row
  and the outbox message together, and nothing reaches the broker before the relay runs.
- The relay: order, marking, a broker that fails half way, and resuming.
- The projection, with duplicates and cancellations, alone and fed by the relay through a
  broker that redelivers.

The visible test uses the new `OrderService(Database)` constructor, so it does not compile
until Part 1 is done.

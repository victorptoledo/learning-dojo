# Outbox and Projection (Python)

The package `events` has a tiny transactional `Database` (orders and an outbox) and a broker to
publish events to. `with db.transaction() as tx:` gives you working copies of both tables, and
commits them only if the block ends normally: an exception throws every change away.

`OrderService.place` publishes **inside** the transaction, before it has finished validating: a
refused order still reaches the broker, and a broker that is down makes the order fail.

`database.py` and `messages.py` are given: do not change them.

## Part 1: the outbox

`OrderService(db)` (no broker any more):

- `place(order_id, customer_id, amount_cents)`: an amount below 1 or an order id that exists
  raises `ValueError`. Otherwise, **in one transaction**, insert an `OrderRow` that is placed,
  and append an unsent `OutboxMessage` with an order-placed `Event` whose id is
  `evt-<order id>-placed`.
- `cancel(order_id)`: an unknown order raises `ValueError`, an already cancelled one
  `RuntimeError`. Otherwise, in one transaction, mark the row cancelled and append an
  order-cancelled `Event` with the id `evt-<order id>-cancelled` and the customer and the
  amount of the row.

## Part 2: the relay

`OutboxRelay(db, broker)` with `relay() -> int` publishes the unsent messages **in outbox
order**, marking each one sent right after the broker accepts it. When the broker raises, it
stops and returns how many it published; the next call starts again from the first unsent
message. A second call with nothing new publishes nothing.

## Part 3: the projection

`OrderSummaryProjection` builds a read model from events: `apply(event)` takes one in, and
`summary(customer_id)` returns the `CustomerSummary` with the number of open orders and their
amount (zeros for a customer it has never seen). A placed order adds one open order and its
amount; a cancelled one removes them. An event whose id it has already applied is **ignored**,
because the relay delivers at least once.

## What the grading tests check

- Refused orders write nothing and publish nothing; placed and cancelled orders write the row
  and the outbox message together, and nothing reaches the broker before the relay runs.
- The relay: order, marking, a broker that fails half way, and resuming.
- The projection, with duplicates and cancellations, alone and fed by the relay through a
  broker that redelivers.

The visible test uses the new `OrderService(db)`, so it fails until Part 1 is done.

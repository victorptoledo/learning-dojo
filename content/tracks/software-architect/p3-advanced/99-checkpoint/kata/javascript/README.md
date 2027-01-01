# Trip Booking Saga (TypeScript)

`travel/` books a trip as a flight, a hotel and a car, each with its own supplier. The
suppliers answer through a message channel that delivers **at least once**, so the same reply
can arrive twice. Today:

- `Trip` is anemic, with public fields for everything, and applies `SupplierReply` messages
  itself, so the domain depends on the messaging folder;
- `TripBookingSaga` uses `InMemoryTrips` directly, asks for the next leg after any reply, and
  when a supplier refuses, it cancels the trip and **leaves the legs already reserved booked**;
- a duplicate reply asks for the next leg again, and a reply nobody expects crashes the saga.

`travel/domain/leg.ts` and `travel/messaging/suppliers.ts` are given: do not change them.

## The target design

| Where | What it holds |
| --- | --- |
| `travel/domain/tripId.ts` | the branded string type `TripId`, made by `tripId(value)`: not blank, or `RangeError` |
| `travel/domain/trip.ts` | `Trip`, the aggregate root: nothing public can be assigned |
| `travel/domain/tripEvents.ts` | `TripEvent`, a union told apart by `type`: `{ type: "TripConfirmed", tripId }` or `{ type: "TripCancelled", tripId, reason }` |
| `travel/domain/trips.ts` | `Trips`, the repository port: `save(trip)`, `find(id): Trip \| undefined` |
| `travel/adapters/inMemoryTrips.ts` | `InMemoryTrips` implements `Trips` |
| `travel/application/tripBookingSaga.ts` | `new TripBookingSaga(trips, bus, publish, deadLetters)` |
| `travel/app.ts` | the composition root: `createSaga(bus, publish, deadLetters): TripBookingSaga` |

The bus, the publisher and the dead letter channel are plain functions: `bus(command)`,
`publish(event)`, `deadLetters(reply, reason)`.

### The trip

- `new Trip(id, traveller, legs)`: a traveller that is not blank and at least one leg, each leg
  at most once (`RangeError`). The legs are booked in the order given. The trip starts pending.
- The getters `id`, `traveller`, `status` and `legs` (a copy); `confirmation(leg)` is the code
  or `undefined`; the getter `nextLeg` is the first leg with no confirmation while the trip is
  pending, and `undefined` otherwise.
- `reserved(leg, confirmation)`: only while pending (`Error("trip is <status>")`), only for the
  next leg (`Error("expected flight, got hotel")`) and with a confirmation that is not blank
  (`RangeError`). The last leg confirms the trip and records `TripConfirmed`.
- `cancel(reason)`: only while pending, with a reason that is not blank. The trip becomes
  cancelled, records `TripCancelled`, and returns the legs to release: the reserved ones,
  **latest first**.
- `pullEvents()` returns the events recorded since the last call and forgets them. A refused
  command changes nothing.

### The saga

- `start(id, traveller, legs): TripId`: an id that exists throws
  `RangeError("trip exists: <id>")`. It saves the trip and sends the command to reserve the
  first leg.
- `handle(reply)`, in this order:
  1. a message id it has already handled is **ignored**: no command, no event, no dead letter;
  2. an unknown trip goes to the dead letter channel with the reason `"unknown trip"`;
  3. a **pending** trip: a reply for any leg but the next one is dead-lettered with
     `"unexpected reply for car"` (its leg) and changes nothing. A reservation is recorded,
     then the saga asks for the next leg, or publishes that the trip is confirmed after the
     last one. A refusal cancels the trip with the leg and the detail as the reason
     (`"hotel refused: fully booked"`), sends a release command for each leg the trip returns,
     in that order, and publishes the cancellation;
  4. a **cancelled** trip: a reservation for a leg the trip has no confirmation for arrived too
     late and would stay booked forever, so the saga releases it. Anything else is ignored;
  5. a **confirmed** trip: the reply is dead-lettered with `"trip is confirmed"`.
- `cancel(id, reason)`: the traveller cancels. An unknown trip throws
  `RangeError("unknown trip <id>")`; a trip that is not pending throws an `Error`. Otherwise,
  like a refusal: release, then publish the cancellation.

Releases are fire and forget: the suppliers confirm them out of band, and this kata does not
track them.

## What the grading tests check

- The graph: the domain uses nothing else of `travel/`; the messages know only the domain; only
  `travel/app.ts` knows the adapters; no folder cycle.
- Every rule of the trip, including that nothing public can be assigned and that refused
  commands change nothing.
- The saga: the order of the commands, compensations, duplicates, dead letters, a cancellation
  by the traveller, a reservation that arrives after it, and several trips at once.

The visible tests describe the target design, so they do not compile until it exists.

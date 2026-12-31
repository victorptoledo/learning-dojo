# Trip Booking Saga (Python)

`travel` books a trip as a flight, a hotel and a car, each with its own supplier. The suppliers
answer through a message channel that delivers **at least once**, so the same reply can arrive
twice. Today:

- `Trip` is anemic, with public attributes for everything, and applies `SupplierReply` messages
  itself, so the domain depends on the messaging package;
- `TripBookingSaga` uses `InMemoryTrips` directly, asks for the next leg after any reply, and
  when a supplier refuses, it cancels the trip and **leaves the legs already reserved booked**;
- a duplicate reply asks for the next leg again, and a reply nobody expects crashes the saga.

`travel/domain/leg.py` and `travel/messaging/suppliers.py` are given: do not change them.

## The target design

| Where | What it holds |
| --- | --- |
| `travel/domain/trip_id.py` | `TripId`, a frozen dataclass `(value)`, not blank, or `ValueError` |
| `travel/domain/trip.py` | `Trip`, the aggregate root: nothing public can be assigned |
| `travel/domain/trip_events.py` | the frozen dataclasses `TripConfirmed(trip_id)` and `TripCancelled(trip_id, reason)`, and `TripEvent`, their union |
| `travel/domain/trips.py` | `Trips`, the repository port, a `Protocol`: `save(trip)`, `find(trip_id) -> Trip \| None` |
| `travel/adapters/in_memory_trips.py` | `InMemoryTrips` provides `Trips` |
| `travel/application/trip_booking_saga.py` | `TripBookingSaga(trips, bus, publish, dead_letters)` |
| `travel/app.py` | the composition root: `create(bus, publish, dead_letters) -> TripBookingSaga` |

The bus, the publisher and the dead letter channel are plain functions: `bus(command)`,
`publish(event)`, `dead_letters(reply, reason)`.

### The trip

- `Trip(id, traveller, legs)`: a traveller that is not blank and at least one leg, each leg at
  most once (`ValueError`). The legs are booked in the order given. The trip starts pending.
- The properties `id`, `traveller`, `status` and `legs` (a tuple); `confirmation(leg)` is the
  code or `None`; the property `next_leg` is the first leg with no confirmation while the trip
  is pending, and `None` otherwise.
- `reserved(leg, confirmation)`: only while pending (`RuntimeError("trip is <status>")`), only
  for the next leg (`RuntimeError("expected flight, got hotel")`) and with a confirmation that
  is not blank (`ValueError`). The last leg confirms the trip and records `TripConfirmed`.
- `cancel(reason)`: only while pending, with a reason that is not blank. The trip becomes
  cancelled, records `TripCancelled`, and returns the legs to release: the reserved ones,
  **latest first**.
- `pull_events()` returns the events recorded since the last call and forgets them. A refused
  command changes nothing.

### The saga

- `start(trip_id, traveller, legs) -> TripId`: an id that exists raises
  `ValueError("trip exists: <id>")`. It saves the trip and sends the command to reserve the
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
- `cancel(trip_id, reason)`: the traveller cancels. An unknown trip raises
  `ValueError("unknown trip <id>")`; a trip that is not pending raises `RuntimeError`.
  Otherwise, like a refusal: release, then publish the cancellation.

Releases are fire and forget: the suppliers confirm them out of band, and this kata does not
track them.

## What the grading tests check

- The graph: the domain uses nothing else of `travel`; the messages know only the domain; only
  `travel.app` knows the adapters; no package cycle.
- Every rule of the trip, including that nothing public can be assigned and that refused
  commands change nothing.
- The saga: the order of the commands, compensations, duplicates, dead letters, a cancellation
  by the traveller, a reservation that arrives after it, and several trips at once.

The visible tests describe the target design, so they do not run until it exists.

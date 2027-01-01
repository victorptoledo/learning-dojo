# Trip Booking Saga (C#)

`Dojo.Travel` books a trip as a flight, a hotel and a car, each with its own supplier. The
suppliers answer through a message channel that delivers **at least once**, so the same reply
can arrive twice. Today:

- `Trip` is anemic, with public setters for everything, and applies `SupplierReply` messages
  itself, so the domain depends on the messaging namespace;
- `TripBookingSaga` uses `InMemoryTrips` directly, asks for the next leg after any reply, and
  when a supplier refuses, it cancels the trip and **leaves the legs already reserved booked**;
- a duplicate reply asks for the next leg again, and a reply nobody expects crashes the saga.

`Travel/Domain/Leg.cs` and `Travel/Messaging/Suppliers.cs` are given: do not change them.

## The target design

| Where | What it holds |
| --- | --- |
| `Travel/Domain` | `TripId`, a **record** `(string Value)`, not blank, or `ArgumentException` |
| `Travel/Domain` | `Trip`, the aggregate root: a **sealed** class with no public setters |
| `Travel/Domain` | `TripEvent`, an abstract record; the sealed records `TripConfirmed(TripId)` and `TripCancelled(TripId, string Reason)` extend it |
| `Travel/Domain` | `ITrips`, the repository port: `void Save(Trip trip)`, `Trip? Find(TripId id)` |
| `Travel/Adapters` | `InMemoryTrips` implements `ITrips` |
| `Travel/Application` | `TripBookingSaga(ITrips trips, CommandBus bus, Action<TripEvent> publish, DeadLetterChannel deadLetters)` |
| `Travel/App.cs` | the composition root: `static TripBookingSaga Create(CommandBus bus, Action<TripEvent> publish, DeadLetterChannel deadLetters)` |

The bus and the dead letter channel are delegates: `Bus(command)`,
`DeadLetters(reply, reason)`.

### The trip

- `new Trip(id, traveller, legs)`: a traveller that is not blank and at least one leg, each leg
  at most once (`ArgumentException`). The legs are booked in the order given. The trip starts
  pending.
- The properties `Id`, `Traveller`, `Status` and `Legs` (a copy); `Confirmation(leg)` is the
  code or `null`; the property `NextLeg` is the first leg with no confirmation while the trip
  is pending, and `null` otherwise.
- `Reserved(leg, confirmation)`: only while pending
  (`InvalidOperationException("trip is <Status>")`), only for the next leg
  (`InvalidOperationException("expected Flight, got Hotel")`) and with a confirmation that is
  not blank (`ArgumentException`). The last leg confirms the trip and records `TripConfirmed`.
- `Cancel(reason)`: only while pending, with a reason that is not blank. The trip becomes
  cancelled, records `TripCancelled`, and returns the legs to release: the reserved ones,
  **latest first**.
- `PullEvents()` returns the events recorded since the last call and forgets them. A refused
  command changes nothing.

### The saga

- `TripId Start(tripId, traveller, legs)`: an id that exists throws
  `ArgumentException("trip exists: <id>")`. It saves the trip and sends the command to reserve
  the first leg.
- `Handle(reply)`, in this order:
  1. a message id it has already handled is **ignored**: no command, no event, no dead letter;
  2. an unknown trip goes to the dead letter channel with the reason `"unknown trip"`;
  3. a **pending** trip: a reply for any leg but the next one is dead-lettered with
     `"unexpected reply for Car"` (its leg) and changes nothing. A reservation is recorded,
     then the saga asks for the next leg, or publishes that the trip is confirmed after the
     last one. A refusal cancels the trip with the leg and the detail as the reason
     (`"Hotel refused: fully booked"`), sends a release command for each leg the trip returns,
     in that order, and publishes the cancellation;
  4. a **cancelled** trip: a reservation for a leg the trip has no confirmation for arrived too
     late and would stay booked forever, so the saga releases it. Anything else is ignored;
  5. a **confirmed** trip: the reply is dead-lettered with `"trip is confirmed"`.
- `Cancel(tripId, reason)`: the traveller cancels. An unknown trip throws
  `ArgumentException("unknown trip <id>")`; a trip that is not pending throws
  `InvalidOperationException`. Otherwise, like a refusal: release, then publish the
  cancellation.

Releases are fire and forget: the suppliers confirm them out of band, and this kata does not
track them.

## What the grading tests check

- The graph: the domain uses nothing else of `Dojo.Travel`; the messages know only the domain;
  only `App` knows the adapters; no namespace cycle.
- Every rule of the trip, including that it has no public setters and that refused commands
  change nothing.
- The saga: the order of the commands, compensations, duplicates, dead letters, a cancellation
  by the traveller, a reservation that arrives after it, and several trips at once.

The visible tests describe the target design, so they do not compile until it exists.

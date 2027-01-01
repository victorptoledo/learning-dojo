# Trip Booking Saga (Go)

`dojo/travel` books a trip as a flight, a hotel and a car, each with its own supplier. The
suppliers answer through a message channel that delivers **at least once**, so the same reply
can arrive twice. Today:

- `Trip` is anemic, with exported fields for everything, and takes in any answer, for any leg,
  in any state;
- `saga.Saga` uses `memory.Trips` directly, asks for the next leg after any reply, and when a
  supplier refuses, it cancels the trip and **leaves the legs already reserved booked**;
- a duplicate reply asks for the next leg again, and a reply nobody expects crashes the saga.

`travel/trip/leg.go` and `travel/suppliers/suppliers.go` are given: do not change them.

## The target design

| Where | What it holds |
| --- | --- |
| `travel/trip` | `ID`, a string type |
| `travel/trip` | `Trip`, the aggregate root: a struct with no exported fields |
| `travel/trip` | `Event`, an interface that other packages cannot implement; the structs `Confirmed{TripID}` and `Cancelled{TripID, Reason}` do |
| `travel/saga` | `Trips`, the repository port, declared where it is used: `Save(*trip.Trip)`, `Find(trip.ID) (*trip.Trip, bool)` |
| `travel/memory` | `Trips` provides the port; `memory.NewTrips()` makes it |
| `travel/saga` | `saga.New(trips, bus, publish, deadLetters) *Saga` |
| `travel/travel.go` | the composition root: `travel.New(bus, publish, deadLetters) *saga.Saga` |

The bus, the publisher and the dead letter channel are functions: `Bus(command)`,
`Publish(event)`, `DeadLetters(reply, reason)`.

### The trip

- `trip.New(id, traveller, legs...) (*Trip, error)`: an id and a traveller that are not blank
  and at least one leg, each leg at most once (otherwise an error). The legs are booked in the
  order given. The trip starts pending.
- The methods `ID`, `Traveller`, `Status` and `Legs` (a copy); `Confirmation(leg)` is the code
  and whether there is one; `NextLeg()` is the first leg with no confirmation while the trip is
  pending, and `false` as its second result otherwise.
- `Reserved(leg, confirmation) error`: only while pending (`trip is <status>`), only for the
  next leg (`expected flight, got hotel`) and with a confirmation that is not blank. The last
  leg confirms the trip and records `Confirmed`.
- `Cancel(reason) ([]Leg, error)`: only while pending, with a reason that is not blank. The
  trip becomes cancelled, records `Cancelled`, and returns the legs to release: the reserved
  ones, **latest first**.
- `PullEvents()` returns the events recorded since the last call and forgets them. A refused
  command changes nothing.

### The saga

- `Start(tripID string, traveller string, legs ...trip.Leg) error`: an id that exists is the
  error `trip exists: <id>`. It saves the trip and sends the command to reserve the first leg.
- `Handle(reply) error`, in this order:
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
- `Cancel(tripID, reason) error`: the traveller cancels. An unknown trip is the error
  `unknown trip <id>`; a trip that is not pending is an error. Otherwise, like a refusal:
  release, then publish the cancellation.

Releases are fire and forget: the suppliers confirm them out of band, and this kata does not
track them.

## What the grading tests check

- The graph: `travel/trip` imports nothing else of `travel`; `travel/suppliers` knows only
  `travel/trip`; only `travel` itself knows `travel/memory`.
- Every rule of the trip, including that it has no exported fields and that refused commands
  change nothing.
- The saga: the order of the commands, compensations, duplicates, dead letters, a cancellation
  by the traveller, a reservation that arrives after it, and several trips at once.

The visible tests describe the target design, so they do not compile until it exists.

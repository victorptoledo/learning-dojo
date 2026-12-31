# One Room, Many Meetings

Practice for *Design an Aggregate*. Which object must know that two meetings do not overlap? A meeting cannot: it knows only itself. A service could ask the database, but the next service will forget it. So the **room** guards its own calendar. Write a value object and an aggregate.

**`Slot(LocalDateTime start, LocalDateTime end)`** is a record. The end is not a part of it: 10–11 and 11–12 do not overlap. The end must be after the start, both must be on full quarters of an hour (`:00`, `:15`, `:30`, `:45`, no seconds), or it is an `IllegalArgumentException`. `boolean overlaps(Slot other)`.

**`Room(String name, int seats)`** is the aggregate root:

| Method | What it does |
| --- | --- |
| `String book(String organizer, int people, Slot slot)` | returns the id of the booking, a new one for each booking. `Refused` with a reason when it does not work |
| `void move(String id, String by, Slot slot)` | gives the booking another slot. It may overlap with its **own** old slot |
| `void cancel(String id, String by)` | removes the booking |
| `List<Booking> bookings()` | sorted by start. Nobody can change the room with this list |
| `List<Event> takeEvents()` | what has happened since the last call, in order, and then forgets it |

`Booking(id, organizer, people, slot)` is a record. The reasons of `Refused`, checked in this order:

- `room has 6 seats` when more people come;
- `only ada can change this booking` for a wrong `by`;
- `taken by bob` when it overlaps with another booking (the earliest of them).

An unknown id: `NoSuchElementException`. Fewer than one person: `IllegalArgumentException`. After any exception the room is **as before**, and there is no event.

The events are records of the sealed interface `Event`: `Booked(room, id, slot)`, `Moved(room, id, from, to)`, `Cancelled(room, id)`. Moving to the same slot is no event.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

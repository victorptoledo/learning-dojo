# The Trip Builder

Practice for *Checkpoint 2*. `new Trip("Lisbon", "Porto", null, 2, true, List.of(), "")`: who can read that? Write a **builder**.

```java
Trip trip = Trip.builder("Lisbon", "Porto")
        .on(LocalDate.of(2030, 5, 1))
        .stop("Coimbra")
        .stop("Aveiro")
        .seats(2)
        .build();
Trip back = trip.toBuilder().seats(3).build();
```

- `Trip` is a record with `from`, `to`, `day`, `stops` and `seats`. `stops` is a copy that nobody can change.
- `builder(from, to)` has the two things that every trip needs. `seats` is `1` when nobody says something else, and there are no stops.
- `build()` checks everything and reports **all** problems at once, in this order, in one `IllegalStateException` with the message `day is missing; seats must be 1 to 8`:

| Problem | Text |
| --- | --- |
| `from` and `to` are the same | `from and to are the same` |
| no day | `day is missing` |
| seats outside 1 to 8 | `seats must be 1 to 8` |
| a stop that is `from`, `to` or another stop | `stop Porto is there twice` (one text for each such stop) |

- A builder can be used again after `build()`. Trips that it made before must not change.
- `toBuilder()` starts with the values of a trip: this is the **prototype** idea. The first trip does not change.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

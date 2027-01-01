# Event Window (C#)

A monitoring agent receives a stream of request events (time, user, latency) and must answer,
at any moment, questions about the **last `windowMillis` milliseconds**: how many requests, how
many distinct users, how many from one user, the worst latency and the average latency. The
stream is long (millions of events) and the window can hold hundreds of thousands of them, so
every question must be answered in **O(1)** (amortised), never by scanning the window.

```csharp
var window = new EventWindow(1_000); // the last second
window.Record(100, "ada", 30);
window.Record(400, "bob", 90);
window.Record(900, "ada", 50);
window.Count;                        // 3
window.DistinctUsers;                // 2
window.MaxLatency;                   // 90
window.AdvanceTo(1_400);             // the events at 100 and 400 leave: 400 <= 1400 - 1000
window.Count;                        // 1
window.MaxLatency;                   // 50
```

## The window

- The clock starts at `0`. `Record(timestamp, ...)` and `AdvanceTo(now)` move it forward; a
  time earlier than the clock throws `ArgumentException`, or a subclass of it (equal is fine).
- An event is **in the window** while `timestamp > now - windowMillis`.
- `windowMillis < 1`, a `null` or blank user, or a negative latency throw `ArgumentException`
  (or a subclass).

## Questions

| Method | Returns |
| --- | --- |
| `Now` | the clock |
| `Count` | events in the window |
| `DistinctUsers` | distinct users with at least one event in the window |
| `CountFor(user)` | that user's events in the window (0 for an unknown user) |
| `MaxLatency` | the largest latency in the window, or `null` |
| `AverageLatency` | the mean latency in the window, or `null` |

## The structures you need

This is the integration kata of the Fundamentals phase: each question maps to one structure
from it.

- A **queue** (`Queue<T>`) of the events, oldest first: the oldest is the next to leave.
- A **hash map** from user to count, updated on arrival and departure; remove a user whose
  count reaches 0, so its size is the number of distinct users.
- A running **sum** of the latencies for the average.
- A **monotonic deque** (`LinkedList<T>`) for the maximum: it keeps only the events that can
  still become the maximum, in arrival order with decreasing latencies. A new event removes
  every event at the back with a smaller latency (they leave earlier and are smaller, so they
  can never be the maximum again). The front is the maximum; when the front event leaves the
  window, drop it.

The hidden tests compare every answer with a slow reference over random streams, and time a
stream of a million events with a window of 200,000.

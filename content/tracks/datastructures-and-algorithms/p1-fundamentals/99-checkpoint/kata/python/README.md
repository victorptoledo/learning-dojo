# Event Window (Python)

A monitoring agent receives a stream of request events (time, user, latency) and must answer,
at any moment, questions about the **last `window_millis` milliseconds**: how many requests,
how many distinct users, how many from one user, the worst latency and the average latency. The
stream is long (millions of events) and the window can hold hundreds of thousands of them, so
every question must be answered in **O(1)** (amortised), never by scanning the window.

```python
window = EventWindow(1_000)  # the last second
window.record(100, "ada", 30)
window.record(400, "bob", 90)
window.record(900, "ada", 50)
window.count()  # 3
window.distinct_users()  # 2
window.max_latency()  # 90
window.advance_to(1_400)  # the events at 100 and 400 leave: 400 <= 1400 - 1000
window.count()  # 1
window.max_latency()  # 50
```

## The window

- The clock starts at `0`. `record(timestamp, ...)` and `advance_to(now)` move it forward; a
  time earlier than the clock raises `ValueError` (equal is fine).
- An event is **in the window** while `timestamp > now - window_millis`.
- `window_millis < 1`, a blank user or a negative latency raise `ValueError`.

## Questions

| Method | Returns |
| --- | --- |
| `now()` | the clock |
| `count()` | events in the window |
| `distinct_users()` | distinct users with at least one event in the window |
| `count_for(user)` | that user's events in the window (0 for an unknown user) |
| `max_latency()` | the largest latency in the window, or `None` |
| `average_latency()` | the mean latency in the window, or `None` |

## The structures you need

This is the integration kata of the Fundamentals phase: each question maps to one structure
from it.

- A **queue** (`collections.deque`) of the events, oldest first: the oldest is the next to
  leave.
- A **hash map** from user to count, updated on arrival and departure; remove a user whose
  count reaches 0, so its size is the number of distinct users.
- A running **sum** of the latencies for the average.
- A **monotonic deque** for the maximum: it keeps only the events that can still become the
  maximum, in arrival order with decreasing latencies. A new event removes every event at the
  back with a smaller latency (they leave earlier and are smaller, so they can never be the
  maximum again). The front is the maximum; when the front event leaves the window, drop it.

The hidden tests compare every answer with a slow reference over random streams, and time a
stream of 200,000 events with a window of 50,000.

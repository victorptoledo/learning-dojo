# The Turnstile

Practice for *Order State*. The gate of a metro station is a machine with three states. Write it as a **sealed interface** with one record for each state. Each record has only the data that this state needs.

| State | A `coin()` | A `push()` |
| --- | --- | --- |
| `Locked(int pushes)` | `Unlocked(1)` | `Locked(pushes + 1)`; the **third** push in a row gives `Alarm()` |
| `Unlocked(int rides)` | `Unlocked(rides + 1)`: paid for one more person | one person goes through: `Unlocked(rides - 1)`, or `Locked(0)` when that was the last one |
| `Alarm()` | stays | stays |

Every state answers `coin()` and `push()` with the **next** state and changes nothing in itself.

- `reset()` is only for an alarm and gives `Locked(0)`. It exists **only** on `Alarm`: then nobody can reset a gate that is not ringing, because the program does not compile.
- `Gate.light(GateState state)` gives the text of the lamp with a `switch` over the types: `red`, `green x2` (with the number of rides) or `blinking`. Without a `default`: when a fourth state comes, the compiler shows you this place.
- A record refuses data that makes no sense with an `IllegalArgumentException`: `Locked` allows 0 to 2 pushes, `Unlocked` needs at least 1 ride.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

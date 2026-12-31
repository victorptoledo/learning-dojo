# The Time Budget

Practice for *Resilient Client*. A page needs the user, the cart and some recommendations. Every call has "a timeout of 3 seconds", so in the worst case the visitor waits 9. A **deadline** is better: one point in time for all together, and every call gets only what is **left**. Write two classes.

**`Budget(Duration total, Clock clock)`** starts at once.

| Method | Returns |
| --- | --- |
| `left()` | the time that is left, never below zero |
| `timeout(Duration wanted)` | the time limit for the next call: `wanted`, or what is left when that is less. With nothing left: `TooLate` |
| `share(Duration most, Duration reserve)` | a smaller budget for a part of the work, on the same clock: at most `most`, and so that `reserve` is still left for you afterwards. It can be empty |

**`Page.load(Budget budget, List<Part> parts)`** loads the parts in their order and returns a map from the name to the text, in the same order. A `Part` has `name`, `required`, `usual` (how long it takes most of the time) and `loader`, a function that gets its time limit.

- The limit of each part is `budget.timeout(usual * 3)`.
- An **optional** part is skipped when less than `usual` is left: why start work that cannot be finished? It is also skipped when its loader throws. A skipped part is not in the map.
- A **required** part is always tried while there is any time. When its loader throws, the exception goes on. Without any time left: `TooLate` with the name of the part.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

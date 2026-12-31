# Busy or Stuck?

Practice for *RED Report*. RED looks at a service from outside. For a **resource**, such as a CPU, a disk or a pool of workers, there are three other questions (the *USE* method): how busy is it (*utilisation*), who waits for it (*saturation*), and does it fail (*errors*)? Write `use.py`.

Every few seconds you get a `Reading(time, busy, waiting, errors)`. `busy` and `errors` are **counters**: the seconds in which a worker was busy, and the mistakes, both since the start of the program. `waiting` is the length of the queue right now. A resource has `size` workers: with 4 workers, 4 busy seconds can go by in one second.

**`use(readings, size) -> Use`** for readings in the order of their time:

- `average`: how busy it was between the first and the last reading, from 0 to 1;
- `peak`: the highest value between two **neighbours**. An average of 50% can be 100% for half of the time;
- `waiting`: the average of all queue lengths;
- `errors`: the mistakes per **minute**, between the first and the last reading.

Fewer than two readings, a time that does not grow, or a counter that becomes smaller (the program has started again) is a `ValueError`.

**`verdict(use) -> str`**: the first that fits:

| Verdict | When |
| --- | --- |
| `failing` | there are errors |
| `full` | the average is at least 0.9 and somebody waits: more workers will help |
| `blocked` | the average is below 0.5, and at least 1 waits on average: the workers themselves wait for something else, and more of them will **not** help |
| `bursts` | the peak is at least 0.9 and somebody waits |
| `fine` | otherwise |

**`report(resources) -> list[str]`**: `resources` is a dictionary from the name to `(readings, size)`. One line for each that is not `fine`, such as `disk: full (95% busy, 3.5 waiting)`, in the order of the table, and then by name. The percent are rounded, and the waiting has one digit.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

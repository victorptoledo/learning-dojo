# Race Results

Practice for *Sales CSV Report*. A timing chip writes one line for each runner:
`runner;club;minutes:seconds`.

```text
Ada;Owls;21:05
Alan;Foxes;19:47

Grace;Owls;19:59
```

## 1. `Results.parse(text)`

Blank lines are skipped, but they **count** in the line numbers, which start at 1. Fields are trimmed.
Return the runs in input order. At the **first** bad line, throw `BadResultException` (already
written) with the line number and the reason:

| Problem | Reason (exact text) |
| --- | --- |
| not exactly 3 fields | `expected 3 fields but found 2` |
| empty runner or club | `missing runner or club` |
| a time that is not whole minutes, `:` and whole seconds from 0 to 59 | `bad time '21:75'` |

When a `NumberFormatException` is the origin of the problem, pass it as the **cause**; otherwise the cause
is `null`.

## 2. `Report` (use streams)

- `podium(runs, n)`: the names of the `n` fastest runners, fastest first; equal times in alphabetical
  order.
- `bestByClub(runs)`: club → the lowest number of seconds, **sorted by club**.
- `averageSeconds(runs)`: an `OptionalDouble`, empty without runs.
- `clubsWith(runs, atLeast)`: the clubs with that many runners or more, sorted.

> Tip: `line.split(";", -1)` keeps empty fields at the end. `Comparator.comparingInt(Run::seconds)`,
> `Collectors.toMap(key, value, Math::min, TreeMap::new)`, `mapToInt(...).average()`,
> `Collectors.groupingBy(..., Collectors.counting())`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

# Slow and Expensive

Practice for *Refund Copilot*. Every step of your agent leaves a **span**: a name, a start, an end and the span that started it. A list of 40 spans explains nothing. Write `trace_report.py` with functions that do. A `Span` has `id`, `parent` (the id or `None`), `name`, `start`, `end` (in seconds) and `cost` (in dollars, only for its own work).

- **`total_cost(spans) -> dict[str, float]`**: for each span id, its own cost and that of everything below it.
- **`self_time(spans) -> dict[str, float]`**: for each id, the time in which **none** of its direct children was running. Children can run at the same time: two children from 0 to 4 and from 2 to 6 cover 6 seconds, not 8. A child can also end after its parent. Count only the part inside of the parent.
- **`critical_path(spans) -> list[str]`**: the names on the way that decided how long everything took. Start with the root. Then go to the child that **ended last** (the same end: the one that started first, then the smaller id), and so on until there are no more children. Making any other step faster does not help.
- **`report(spans) -> str`**: a tree. The children are sorted by start, then by id:

```text
answer 9.0s $0.40
  search 2.0s $0.00
  model 6.5s $0.40
```

Each line has two spaces for each level, the name, the duration of the span with one digit after the point, and the **total** cost with two digits.

There is exactly one root. No root, two roots or an unknown parent: `ValueError` in all four functions. The spans can be in any order, and a trace can be thousands of levels deep only by a mistake: a limit of 1,000 levels is fine.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

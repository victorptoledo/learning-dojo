Write the class `Store(path)`, which keeps its data in an SQLite file, so that another `Store` on the same path sees it, and has `close()`.

- **`add(rows)`** saves `(name, minute, good, total)` rows: how many events of an objective ended in that minute, and how many of them were good. A
  minute that is sent **again replaces** the old counts, because the sender repeats when an answer gets lost, and corrects late data. If `good` is
  negative or larger than `total` in any row, raise `ValueError` and save **none** of them.
- **`window(slo, end, minutes)`** returns `(good, total)` for the minutes after `end - minutes`, up to and **including** `end`. With no data, `(0, 0)`.
- **`latest(name)`** returns the last minute with data for that objective, or `None`.

What `window` counts depends on the kind of the `Slo`:

- `events`: the events themselves.
- `slices`: **minutes**. Each minute with at least one event is one slice, and it is good if at least `slice_good` percent of its events were good.

> [!NOTE]
> Slices answer "for how much of the time did it work?", which is what an availability promise in a contract usually means. They treat a quiet
> minute at night like a busy one at noon. Events answer "how many customers were hurt?". The same incident can spend a very different share of
> the two budgets.

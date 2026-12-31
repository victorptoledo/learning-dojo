# The Waterfall

Practice for *Trace Context*. Every tracing tool draws the same picture: one bar for each span, below its parent, at the place in time where it ran. Write `waterfall.py`. A `Span` has `id`, `parent` (an id or `None`), `name`, `start` and `end` in whole milliseconds, and `error`.

**`draw(spans, width=20) -> str`**

```text
checkout  ████████████████████  200 ms
  stock   ██··················   20 ms
  pay     ···███████████████··  150 ms !
    bank  ····██████████████··  130 ms !
```

- A parent comes before its children, and each level is moved by two spaces. Children, and also spans without a parent, are sorted by `start`, then by `name`, then by `id`.
- The first column is as wide as its longest text. Two spaces come between the columns. The number is right-aligned, and ` !` stands behind a span with an error.
- The picture goes from the earliest start to the latest end of **all** spans. With this length `L`, a bar begins at the column `floor((start - first) * width / L)` and ends before `ceil((end - first) * width / L)`. Every bar has at least one `█`, also a span of 0 ms at the very end: then it is in the last column. `L` can be 0: all bars are one `█` in the first column.
- A span whose parent is not there: part of the trace was lost. Draw it like one without a parent, with `? ` in front of its name.
- No spans: an empty text.

**`own_time(spans, id) -> int`** returns the milliseconds of a span in which **none** of its children were running. Children can run at the same time, so do not only add them up. And a child can run longer than its parent, when nobody waited for it: only the part inside of the parent counts. An unknown id: `KeyError`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

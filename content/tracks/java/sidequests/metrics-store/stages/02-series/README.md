Write `Series`: a named list of chunks. `Aggregate` and `Bucket` are given; a stub of
`Series` shows its methods.

- `append(time, value)` adds to the last chunk, or to a new one when it holds
  `CHUNK_POINTS` (120) points. A time not after the series' last one throws
  `IllegalArgumentException`.
- `size()`, `chunkCount()`, `bytesUsed()` (the sum of the chunks) and `lastTime()`
  (`IllegalStateException` when empty).
- `range(from, to, consumer)`: the points with `from <= time < to`, in order. Decode only the
  chunks that can hold some: skip a chunk that ends before `from`, stop at the first one that
  starts at or after `to`. A chunk knows its first and last time without decoding anything.
- `downsample(from, to, step, aggregate)`: the points of the range grouped in buckets
  `[from + k * step, from + (k + 1) * step)`, one `Bucket(start, value)` per bucket that has
  points, in order. `COUNT`, `SUM`, `MIN`, `MAX`, `AVG` and `LAST` (the latest point's value).
  `step <= 0` or `to < from` throws `IllegalArgumentException`; `from == to` is empty.

`Math.floorDiv` finds a bucket for negative times too. Keep one running accumulator, not a
list per bucket: a day of points at one a second is 86,400 of them.

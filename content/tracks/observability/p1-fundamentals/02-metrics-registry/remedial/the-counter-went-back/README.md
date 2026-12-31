# The Counter Went Back

Practice for *Metrics Registry*. You wrote the side that counts. Now write the side that **reads**. Everybody types `rate(…)` and `histogram_quantile(…)`, and few know what they calculate. Write `reading.py`. A series is a list of samples `(time, value)`, sorted by time.

**`increase(samples, start, end) -> float | None`** says how much a counter has grown, with the samples after `start` and until `end` (`start < time <= end`).

- A counter never goes down. When a value is **smaller** than the one before, the program has started again at 0. So everything that it has now is new: `9000, 9004, 3, 5` is 4 + 3 + 2 = 9.
- With fewer than two samples nobody can say anything: `None`.
- (Prometheus also guesses the part before the first and after the last sample. We leave this out.)

**`rate(samples, start, end) -> float | None`**: the increase per second, between the first and the last sample that were used.

**`total_rate(series, start, end) -> float`**: the sum of the rates of many series, for example of three copies of one program. A series without a rate is left out. Why not add the counters first, and then take the rate? Try it, with one copy that starts again. That is why everybody says: *first rate, then sum*.

**`quantile(q, buckets) -> float | None`** estimates a percentile from a histogram. `buckets` is a dictionary from the upper border to the number of values **up to** it. The last border is `math.inf`.

- The searched place is `q * all`. Take the first bucket with at least so many.
- Suppose that the values are spread evenly in this bucket, and go the right part of the way from its lower border (the border before, or 0) to the upper one.
- When it is the last bucket, nobody knows how far it goes: return the largest border below infinity.
- No values at all: `None`. `q` not above 0 or larger than 1, or no bucket for infinity: `ValueError`.

So a p99 from a histogram is never more precise than your buckets.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

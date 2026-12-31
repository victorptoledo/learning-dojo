# One Stands for Twenty

Practice for *Tail Sampler*. After sampling, the numbers are wrong: you have kept every error, but only one of twenty good requests. A dashboard over these traces shows terrible things. The way back is simple, when each trace remembers the **probability** with which it was kept. One that was kept with 0.05 stands for `1 / 0.05 = 20`. Write `estimate.py`. A
`Kept` has a `duration`, a `probability` and an `error` flag.

| Function | Returns |
| --- | --- |
| `weight(kept) -> float` | for how many it stands. A probability not above 0, or above 1, is a `ValueError` |
| `total(all) -> float` | how many there were, all together: the sum of the weights |
| `error_ratio(all) -> float` | the part that failed, 0.0 without any traces |
| `mean(all) -> float \| None` | the average duration, or `None` without any |
| `percentile(all, p) -> float \| None` | sort by duration, and add up the weights until they are at least `p` percent of the total. The duration where you stop is the answer. Compare with a tolerance of `1e-9`. `None` without any traces |
| `error_bar(all) -> float` | how far the estimate of `total` is typically away: the square root of the sum of `(1 - q) / q²`, with the probability `q` of each trace |

A trace that was kept with the probability 1 brings no error at all. One with 0.01 brings a large one: it could easily have been two of them, or none.

**`probability_for(rate, budget) -> float`**: there are `rate` traces per second and you can pay for `budget`: with which probability do you keep them? At most 1, and 1 without any traffic.

**`safe(all, p) -> bool`**: is there enough data for this percentile? Yes, when at least **10** kept traces are at or behind it (they have at least this duration). A p99 from 50 traces is only a rumour.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

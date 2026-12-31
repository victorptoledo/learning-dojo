# Where Does the Time Go?

Practice for *DORA Report*. A long lead time does not say what to fix. Split it into stages. Every `Change` (already
defined in `stages.py`) has four times: `committed_at`, `opened_at` (the pull request), `approved_at` and `deployed_at`.

| Stage | From | To |
| --- | --- | --- |
| `coding` | `committed_at` | `opened_at` |
| `review` | `opened_at` | `approved_at` |
| `release` | `approved_at` | `deployed_at` |

Implement two functions:

- `stage_hours(changes)` returns a dict with the three stages, in this order, and the **median** hours of each one;
- `bottleneck(changes)` returns the name of the stage with the largest median. On a tie, the earlier stage wins.

Both raise `ValueError` when `changes` is empty.

For three changes that waited 2, 3 and 40 hours for a review, `stage_hours(...)["review"]` is `3.0`. One forgotten pull
request does not change the picture, and that is why it is a median.

The arithmetic: `(b - a) / timedelta(hours=1)` is a float.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

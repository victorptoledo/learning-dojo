# The Expensive Label

Practice for *Cut the Bill, Keep the Numbers*. You pay for each **series**: each different combination of a name and its label values. So one label with many values can cost more than all others together. Find it before you cut. Write `bill.py`. A series is a dictionary of labels, with the name of the metric in `__name__`.

**`by_metric(series) -> list[tuple[str, int]]`**: each metric with its number of different series, the largest first, then by name. The same series can be in the list twice. It counts once.

**`labels(series, metric) -> list[Label]`**: for each label of this metric `Label(name, values, left)`:

- `values`: how many different values it has. A series without this label does not count here;
- `left`: how many series are left when you remove this label and join what is equal then.

Sorted by `left`, the smallest first, then by name. An unknown metric gives an empty list. Look at `left`, not at `values`: a label `version` that always changes together with `pod` saves nothing, because `pod` stays.

**`plan(series, used) -> list[Saving]`**: `used` tells what dashboards and alerts read: a dictionary from the metric to the **set** of its labels that somebody uses. For each metric, one `Saving(metric, remove, saved)`:

- a metric that is not in `used`: `remove` is empty, and `saved` is everything. Drop it;
- otherwise `remove` is the sorted tuple of **all** labels that nobody uses, and `saved` is how many series fewer there are without them, all together;
- savings of 0 are left out. The largest first, then by metric.

**`bill(series, used, price) -> tuple[float, float]`**: the cost now and after the whole plan. `price` is for **1000** series.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

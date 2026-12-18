Write lazy datasets.

| Name | Does |
| --- | --- |
| `Context()` | `.jobs` and `.tasks`, both 0 |
| `ctx.parallelize(rows, partitions=2)` | a dataset whose partition `i` holds `rows[i*n//p : (i+1)*n//p]`; fewer than 1 partition is a `ValueError` |
| `ds.num_partitions` | the number of partitions |
| `ds.map(f)`, `ds.filter(f)`, `ds.flat_map(f)` | a **new** dataset with one more step: nothing is computed and `f` is not called yet |
| `ds.explain()` | the plan: `["parallelize(4)", "map", "filter", ...]` |
| `ds.cache()` | from now on each partition of this dataset is kept the first time it is computed; returns the dataset |

**Actions** run the plan. Each is one **job** (`ctx.jobs += 1`), and computing one partition for
it is one **task** (`ctx.tasks += 1`):

| Action | Returns |
| --- | --- |
| `ds.glom()` | the partitions as a list of lists |
| `ds.collect()` | all rows, partition after partition |
| `ds.count()` | the number of rows |
| `ds.take(n)` | the first `n` rows, computing partitions in order only until it has enough |

> [!TIP]
> Make each dataset know its parent and its step, and compute partition `i` by asking the
> parent for its partition `i`: steps that need no other partition (**narrow** steps) then run
> together in one task, as Spark's stages do.

Write `History`, over commits that list the classes they changed (a class listed twice in a
commit counts once).

| Method | Does |
| --- | --- |
| `churn(commits)` | class → number of commits that changed it |
| `shotgun(commits, maxClasses)` | ids of the commits that changed more than `maxClasses` classes: one change, many places, the mark of **shotgun surgery** |
| `changeCoupling(commits, minTogether, minConfidence)` | `Coupling(a, b, together, confidence)` for each pair of classes changed together in at least `minTogether` commits, with `confidence = together / churn of the less-changed class` (2 decimals) at least `minConfidence` |

In a pair, `a` comes before `b` alphabetically. Sort by `together`, most first, then by `a` and
`b`.

> [!NOTE]
> Change coupling finds dependencies no import shows: a DTO and its mapper, or a class and the
> test fixture everyone forgets.

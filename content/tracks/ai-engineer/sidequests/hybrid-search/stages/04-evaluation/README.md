Measure retrieval before tuning it. A golden set is a list of
`{"query": ..., "relevant": [chunk ids]}`.

| Name | Does |
|---|---|
| `recall_at_k(results, relevant, k)` | the share of the relevant ids found in the first `k` results; no relevant ids is a `ValueError` |
| `reciprocal_rank(results, relevant)` | `1 / position` of the first relevant result (positions from 1), `0.0` when there is none |
| `evaluate(search, golden, k=5) -> Report(recall, mrr, misses)` | calls `search(query)` for each case and keeps its first `k` ids; `recall` and `mrr` are the averages over the cases, rounded to 4 decimals; `misses` lists, in order, the queries with no relevant result at all. An empty golden set is a `ValueError` |
| `regressions(baseline, candidate, tolerance=0.01) -> list[str]` | `recall fell from A to B` and then `mrr fell from A to B` when the candidate is more than `tolerance` below the baseline, then `new miss: QUERY` for each miss of the candidate that the baseline did not have |

`Report` is a frozen dataclass with those three fields, in that order.

> [!TIP]
> A list of new misses says more than an average: it names the questions that stopped working.

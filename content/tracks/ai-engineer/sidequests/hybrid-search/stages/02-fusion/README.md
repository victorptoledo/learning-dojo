Add the vector side and the fusion.

| Name | Does |
|---|---|
| `cosine(a, b)` | the cosine similarity; `0.0` when either vector is all zeros; vectors of different lengths are a `ValueError` |
| `VectorIndex(chunks, embed)` | embeds every chunk **once**, when it is built |
| `VectorIndex.search(query, k=5)` | embeds the query and returns at most `k` pairs `(chunk id, cosine rounded to 4 decimals)`, best first, ties by id, only similarities above 0 |
| `rrf(rankings, k=60, limit=5)` | reciprocal rank fusion of several lists of ids: each id scores the sum of `1 / (k + rank)` over the lists it is in (ranks count from 1); at most `limit` pairs `(id, score rounded to 6 decimals)`, best first, ties by id |
| `Hybrid(chunks, embed, depth=20)` | a `Bm25` and a `VectorIndex` over the same chunks |
| `Hybrid.search(query, k=5)` | the ids of `rrf` over the top `depth` ids of each index, at most `k` |

> [!TIP]
> RRF only looks at positions, not scores: BM25 scores and cosines live on different scales, and
> fusing ranks sidesteps normalising them.

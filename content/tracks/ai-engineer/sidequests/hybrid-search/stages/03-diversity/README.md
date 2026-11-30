Five chunks of the same page, or the same paragraph copied into two pages, waste the context
window. Add:

| Name | Does |
|---|---|
| `document_of(chunk_id)` | the part of the id before the first `#` (the whole id without one) |
| `jaccard(a, b)` | the Jaccard similarity of the **sets** of `tokens` of two texts; `1.0` when both have none |
| `diversify(ids, chunks, per_doc, near=0.9)` | walks the ids in order and keeps one unless its document already has `per_doc` kept chunks, or its text has a Jaccard similarity of `near` or more with a chunk already kept; a dropped chunk does not count for its document. `per_doc` below 1 is a `ValueError` |

Then give `Hybrid.search` a `per_doc=None` parameter: with a number, the whole fused ranking is
diversified **before** it is cut to `k` (cutting first would leave fewer than `k` results for
no reason). Without it, nothing changes.

> [!TIP]
> Diversifying is a filter over a ranking, so it composes: the same function works on any
> retriever's output.

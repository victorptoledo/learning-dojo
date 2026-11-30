Write `tokens(text)` and `Bm25(chunks, k1=1.2, b=0.75)` with `search(query, k=5)`. `chunks` maps a
chunk id to its text.

**Tokens:** the runs of `a-z` and `0-9` of the text after `casefold()`, in order, without the
`STOPWORDS` of the starter.

**Scores** (Okapi BM25 with the IDF Lucene uses, which is never negative):

```text
idf(t)      = ln(1 + (N - n(t) + 0.5) / (n(t) + 0.5))       N chunks, n(t) chunks containing t
score(c, q) = sum over the distinct tokens t of q:
              idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(c) / avglen))
```

`tf` is how often `t` occurs in the chunk, `len(c)` its number of tokens and `avglen` the average
over the chunks. A query token that no chunk has adds nothing.

**`search(query, k)`** returns at most `k` pairs `(chunk id, score rounded to 4 decimals)`, best
first, ties by chunk id, and only chunks that share at least one token with the query. An
empty index finds nothing.

> [!TIP]
> Count the terms of every chunk once, when the index is built; a search then only looks up
> numbers.

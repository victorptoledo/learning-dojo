# Sidequest: Hybrid search

Most bad RAG answers are retrieval failures: the right chunk never reached the prompt. Vector
search misses exact words (an error code, a product name); keyword search misses paraphrases
("my parcel has not arrived" against "shipping arrives the next day"). You write the retrieval
of a help centre in `search.py`, in four stages:

1. **BM25:** tokens and a keyword index with the scores search engines use.
2. **Fusion:** a vector index over an embedding function, and reciprocal rank fusion of both
   result lists.
3. **Diversity:** at most N chunks per document and no near-duplicates, so the context window
   holds different facts.
4. **Evaluation:** recall@k and MRR over a golden set, and a check that a change did not make
   retrieval worse.

How it is checked:

- The embedding model is a plain function `embed(text) -> list[float]`; the tests pass a fake
  that counts concept words, so every similarity and every ranking is exact.
- Scores are rounded as each stage says, and ties are broken by chunk id, so the tests compare
  whole result lists.
- Standard library only (`math`, `re`, `collections`). `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI when a reranker model is worth its
latency on top of this, and how you would measure it with stage 4.

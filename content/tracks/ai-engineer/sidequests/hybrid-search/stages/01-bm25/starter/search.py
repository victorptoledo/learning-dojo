"""Hybrid retrieval for RAG: BM25, vectors, fusion, diversity and evaluation. See README.md."""

STOPWORDS = frozenset({"a", "an", "and", "are", "for", "in", "is", "of", "on", "or", "the", "to", "with"})


def tokens(text):
    raise NotImplementedError("todo: write tokens")


class Bm25:
    def __init__(self, chunks, k1=1.2, b=0.75):
        raise NotImplementedError("todo: index the chunks")

    def search(self, query, k=5):
        raise NotImplementedError("todo: write search")

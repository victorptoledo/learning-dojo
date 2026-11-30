"""Hybrid retrieval for RAG: BM25, vectors, fusion, diversity and evaluation. See README.md."""

import math
import re
from collections import Counter

STOPWORDS = frozenset({"a", "an", "and", "are", "for", "in", "is", "of", "on", "or", "the", "to", "with"})


def tokens(text):
    return [token for token in re.findall(r"[a-z0-9]+", text.casefold()) if token not in STOPWORDS]


def ranked(scores, k):
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:k]


# --- stage 1: BM25 ---------------------------------------------------------------------------


class Bm25:
    def __init__(self, chunks, k1=1.2, b=0.75):
        self.k1, self.b = k1, b
        self.terms = {chunk_id: Counter(tokens(text)) for chunk_id, text in chunks.items()}
        self.lengths = {chunk_id: sum(counts.values()) for chunk_id, counts in self.terms.items()}
        self.average = sum(self.lengths.values()) / len(self.lengths) if self.lengths else 0.0
        frequency = Counter()
        for counts in self.terms.values():
            frequency.update(counts.keys())
        total = len(self.terms)
        self.idf = {term: math.log(1 + (total - n + 0.5) / (n + 0.5)) for term, n in frequency.items()}

    def search(self, query, k=5):
        scores = {}
        for term in set(tokens(query)):
            idf = self.idf.get(term)
            if idf is None:
                continue
            for chunk_id, counts in self.terms.items():
                tf = counts.get(term, 0)
                if tf:
                    norm = 1 - self.b + self.b * self.lengths[chunk_id] / self.average
                    scores[chunk_id] = scores.get(chunk_id, 0.0) + idf * tf * (self.k1 + 1) / (tf + self.k1 * norm)
        return [(chunk_id, round(score, 4)) for chunk_id, score in ranked(scores, k)]

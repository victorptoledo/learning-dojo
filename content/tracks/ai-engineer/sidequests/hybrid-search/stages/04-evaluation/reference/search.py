"""Hybrid retrieval for RAG: BM25, vectors, fusion, diversity and evaluation. See README.md."""

import math
import re
from collections import Counter
from dataclasses import dataclass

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


# --- stage 2: vectors and fusion ---------------------------------------------------------------


def cosine(a, b):
    if len(a) != len(b):
        raise ValueError("vectors of different lengths")
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return 0.0 if norm == 0 else sum(x * y for x, y in zip(a, b)) / norm


class VectorIndex:
    def __init__(self, chunks, embed):
        self.embed = embed
        self.vectors = {chunk_id: embed(text) for chunk_id, text in chunks.items()}

    def search(self, query, k=5):
        target = self.embed(query)
        scores = {chunk_id: cosine(target, vector) for chunk_id, vector in self.vectors.items()}
        scores = {chunk_id: score for chunk_id, score in scores.items() if score > 0}
        return [(chunk_id, round(score, 4)) for chunk_id, score in ranked(scores, k)]


def rrf(rankings, k=60, limit=5):
    scores = {}
    for ranking in rankings:
        for position, chunk_id in enumerate(ranking, 1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1 / (k + position)
    return [(chunk_id, round(score, 6)) for chunk_id, score in ranked(scores, limit)]


class Hybrid:
    def __init__(self, chunks, embed, depth=20):
        self.chunks = dict(chunks)
        self.keyword = Bm25(chunks)
        self.vector = VectorIndex(chunks, embed)
        self.depth = depth

    def search(self, query, k=5, per_doc=None):
        keyword = [chunk_id for chunk_id, _ in self.keyword.search(query, self.depth)]
        vector = [chunk_id for chunk_id, _ in self.vector.search(query, self.depth)]
        fused = [chunk_id for chunk_id, _ in rrf([keyword, vector], limit=len(self.chunks))]
        if per_doc is not None:
            fused = diversify(fused, self.chunks, per_doc)
        return fused[:k]


# --- stage 3: diversity ------------------------------------------------------------------------


def document_of(chunk_id):
    return chunk_id.split("#", 1)[0]


def jaccard(a, b):
    a, b = set(tokens(a)), set(tokens(b))
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def diversify(ids, chunks, per_doc, near=0.9):
    if per_doc < 1:
        raise ValueError("per_doc must be at least 1")
    kept, per = [], Counter()
    for chunk_id in ids:
        document = document_of(chunk_id)
        if per[document] >= per_doc:
            continue
        if any(jaccard(chunks[chunk_id], chunks[other]) >= near for other in kept):
            continue
        kept.append(chunk_id)
        per[document] += 1
    return kept


# --- stage 4: evaluation -----------------------------------------------------------------------


@dataclass(frozen=True)
class Report:
    recall: float
    mrr: float
    misses: list[str]


def recall_at_k(results, relevant, k):
    relevant = set(relevant)
    if not relevant:
        raise ValueError("a query needs at least one relevant chunk")
    return len(relevant & set(results[:k])) / len(relevant)


def reciprocal_rank(results, relevant):
    relevant = set(relevant)
    for position, chunk_id in enumerate(results, 1):
        if chunk_id in relevant:
            return 1 / position
    return 0.0


def evaluate(search, golden, k=5):
    if not golden:
        raise ValueError("the golden set is empty")
    recalls, ranks, misses = [], [], []
    for case in golden:
        results = list(search(case["query"]))[:k]
        recalls.append(recall_at_k(results, case["relevant"], k))
        ranks.append(reciprocal_rank(results, case["relevant"]))
        if ranks[-1] == 0:
            misses.append(case["query"])
    return Report(round(sum(recalls) / len(golden), 4), round(sum(ranks) / len(golden), 4), misses)


def regressions(baseline, candidate, tolerance=0.01):
    found = []
    for name in ("recall", "mrr"):
        before, after = getattr(baseline, name), getattr(candidate, name)
        if after < before - tolerance:
            found.append(f"{name} fell from {before} to {after}")
    for query in candidate.misses:
        if query not in baseline.misses:
            found.append(f"new miss: {query}")
    return found

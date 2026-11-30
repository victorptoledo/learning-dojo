"""Stage 4 contract: recall@k and MRR over a golden set, and a regression check between two retrievers."""

import pytest

from corpus import CHUNKS, embed
from search import Bm25, Hybrid, Report, evaluate, recall_at_k, reciprocal_rank, regressions

GOLDEN = [
    {"query": "refund card days", "relevant": ["refunds#1"]},
    {"query": "my parcel has not arrived", "relevant": ["shipping#2", "shipping#1"]},
    {"query": "account hacked", "relevant": ["security#2"]},
    {"query": "receipt for big refunds", "relevant": ["refunds#2"]},
]


def keyword_only(query):
    return [chunk_id for chunk_id, _ in Bm25(CHUNKS).search(query, 5)]


def test_recall_is_the_share_of_relevant_chunks_in_the_first_k():
    assert recall_at_k(["a", "b", "c"], ["a", "c", "x"], k=3) == pytest.approx(2 / 3)
    assert recall_at_k(["a", "b", "c"], ["c"], k=2) == 0.0
    with pytest.raises(ValueError):
        recall_at_k(["a"], [], k=1)


def test_the_reciprocal_rank_is_one_over_the_first_hit():
    assert reciprocal_rank(["x", "a", "b"], ["b", "a"]) == 0.5
    assert reciprocal_rank(["a"], ["a"]) == 1.0
    assert reciprocal_rank(["x", "y"], ["a"]) == 0.0


def test_keywords_alone_miss_the_paraphrase():
    assert evaluate(keyword_only, GOLDEN, k=3) == Report(recall=0.75, mrr=0.75, misses=["my parcel has not arrived"])


def test_the_hybrid_search_finds_everything():
    hybrid = Hybrid(CHUNKS, embed)
    assert evaluate(lambda query: hybrid.search(query, 3), GOLDEN, k=3) == Report(1.0, 1.0, [])


def test_k_cuts_what_the_retriever_returns():
    hybrid = Hybrid(CHUNKS, embed)
    assert evaluate(lambda query: hybrid.search(query, 10), GOLDEN, k=1) == Report(0.875, 1.0, [])


def test_an_empty_golden_set_is_a_mistake():
    with pytest.raises(ValueError):
        evaluate(keyword_only, [])


def test_regressions_name_every_metric_that_fell_and_every_new_miss():
    hybrid = evaluate(lambda query: Hybrid(CHUNKS, embed).search(query, 3), GOLDEN, k=3)
    keyword = evaluate(keyword_only, GOLDEN, k=3)
    assert regressions(hybrid, keyword) == [
        "recall fell from 1.0 to 0.75",
        "mrr fell from 1.0 to 0.75",
        "new miss: my parcel has not arrived",
    ]
    assert regressions(keyword, hybrid) == []


def test_a_drop_within_the_tolerance_is_not_a_regression():
    before, after = Report(0.8, 0.7, []), Report(0.795, 0.695, [])
    assert regressions(before, after) == []
    assert regressions(before, after, tolerance=0.001) == ["recall fell from 0.8 to 0.795", "mrr fell from 0.7 to 0.695"]

"""Stage 2 contract: cosine similarity, a vector index, reciprocal rank fusion and the hybrid search."""

import pytest

from corpus import CHUNKS, embed
from search import Hybrid, VectorIndex, cosine, rrf


def test_cosine_measures_the_angle():
    assert cosine([1.0, 0.0], [2.0, 0.0]) == pytest.approx(1.0)
    assert cosine([1.0, 0.0], [0.0, 3.0]) == pytest.approx(0.0)
    assert cosine([1.0, 1.0], [1.0, 0.0]) == pytest.approx(0.7071, abs=1e-4)
    assert cosine([0.0, 0.0], [1.0, 1.0]) == 0.0
    with pytest.raises(ValueError):
        cosine([1.0], [1.0, 2.0])


def test_the_vector_index_ranks_by_similarity_and_drops_unrelated_chunks():
    index = VectorIndex(CHUNKS, embed)
    assert index.search("card refund", k=3) == [("refunds#2", 1.0), ("refunds#1", 0.7071), ("refunds#3", 0.7071)]
    assert index.search("my parcel has not arrived") == [("shipping#1", 0.8944), ("shipping#2", 0.7071)]
    assert index.search("nothing here") == []


def test_each_chunk_is_embedded_once_when_the_index_is_built():
    seen = []

    def counting(text):
        seen.append(text)
        return embed(text)

    index = VectorIndex(CHUNKS, counting)
    index.search("refund")
    index.search("parcel")
    assert len(seen) == len(CHUNKS) + 2


def test_reciprocal_rank_fusion_adds_one_over_k_plus_rank():
    assert rrf([["a", "b", "c"], ["c", "a"]], limit=3) == [("a", 0.032522), ("c", 0.032266), ("b", 0.016129)]
    assert rrf([["a", "b"], ["b", "a"]], k=1, limit=2) == [("a", 0.833333), ("b", 0.833333)]
    assert rrf([[], []]) == []


def test_the_hybrid_search_finds_what_the_keywords_miss():
    hybrid = Hybrid(CHUNKS, embed)
    assert hybrid.search("my parcel has not arrived") == ["shipping#1", "shipping#2"]


def test_the_hybrid_search_keeps_what_the_keywords_find():
    hybrid = Hybrid(CHUNKS, embed)
    assert hybrid.search("refunds receipt", k=4) == ["refunds#2", "refunds#1", "refunds#3", "shipping#1"]
    assert hybrid.search("account hacked") == ["security#2", "security#1"]


def test_the_depth_limits_each_list_before_fusion():
    shallow = Hybrid(CHUNKS, embed, depth=1)
    assert shallow.search("refunds receipt", k=5) == ["refunds#2"]

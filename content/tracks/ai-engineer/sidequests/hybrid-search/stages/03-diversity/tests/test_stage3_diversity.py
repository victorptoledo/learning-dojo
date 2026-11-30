"""Stage 3 contract: at most N chunks per document and no near-duplicates in the context."""

import pytest

from corpus import CHUNKS, embed
from search import Hybrid, diversify, document_of, jaccard


def test_the_document_is_the_part_before_the_hash():
    assert document_of("refunds#2") == "refunds"
    assert document_of("faq") == "faq"
    assert document_of("a#b#c") == "a"


def test_jaccard_compares_the_sets_of_tokens():
    assert jaccard("Refunds take days", "days take refunds!") == 1.0
    assert jaccard("refunds card", "refunds receipt") == pytest.approx(1 / 3)
    assert jaccard("the", "of") == 1.0


def test_each_document_keeps_its_first_chunks_only():
    ids = ["refunds#2", "refunds#1", "shipping#1", "refunds#3", "shipping#2", "security#1"]
    assert diversify(ids, CHUNKS, per_doc=1) == ["refunds#2", "shipping#1", "security#1"]


def test_near_duplicates_are_dropped_even_within_the_limit():
    ids = ["refunds#1", "refunds#3", "refunds#2"]
    assert diversify(ids, CHUNKS, per_doc=5) == ["refunds#1", "refunds#2"]


def test_a_dropped_duplicate_does_not_use_up_its_document():
    ids = ["refunds#1", "refunds#3", "refunds#2"]
    assert diversify(ids, CHUNKS, per_doc=2) == ["refunds#1", "refunds#2"]


def test_the_threshold_can_be_changed():
    chunks = {"a#1": "red green blue", "b#1": "red green yellow"}
    assert diversify(["a#1", "b#1"], chunks, per_doc=1) == ["a#1", "b#1"]
    assert diversify(["a#1", "b#1"], chunks, per_doc=1, near=0.5) == ["a#1"]


def test_per_doc_must_be_positive():
    with pytest.raises(ValueError):
        diversify(["a#1"], {"a#1": "x"}, per_doc=0)


def test_the_hybrid_search_can_diversify_before_cutting_to_k():
    hybrid = Hybrid(CHUNKS, embed)
    assert hybrid.search("refund card days", k=4) == ["refunds#1", "refunds#3", "security#1", "refunds#2"]
    assert hybrid.search("refund card days", k=3, per_doc=1) == ["refunds#1", "security#1", "shipping#1"]
    assert hybrid.search("refunds receipt", k=4, per_doc=1) == ["refunds#2", "shipping#1"]

"""Stage 1 contract: tokens and a BM25 keyword index with exact scores."""

import math

from corpus import CHUNKS
from search import Bm25, tokens


def test_tokens_are_lower_case_words_and_numbers_without_stopwords():
    assert tokens("The Refunds of 2026, AND two-factor!") == ["refunds", "2026", "two", "factor"]
    assert tokens("") == []


def test_the_scores_follow_bm25():
    assert Bm25(CHUNKS).search("refunds receipt") == [("refunds#2", 2.4042), ("refunds#1", 0.7948), ("refunds#3", 0.7948)]


def test_a_rare_term_weighs_more_than_a_common_one():
    index = Bm25(CHUNKS)
    assert index.search("password hacked") == [("security#2", 1.6094)]
    assert index.search("working days") == [
        ("refunds#1", 1.5896), ("refunds#3", 1.5896), ("shipping#2", 0.891), ("security#1", 0.8402)]


def test_the_idf_is_the_lucene_one_and_never_negative():
    index = Bm25({"a": "cat", "b": "cat", "c": "cat dog"})
    # "cat" is in all three chunks: idf = ln(1 + (3 - 3 + 0.5) / (3 + 0.5))
    expected = math.log(1 + 0.5 / 3.5) * 2.2 / (1 + 1.2 * (1 - 0.75 + 0.75 * 1 / (4 / 3)))
    assert index.search("cat", k=1) == [("a", round(expected, 4))]


def test_a_query_word_counts_once_however_often_it_is_repeated():
    index = Bm25(CHUNKS)
    assert index.search("refunds refunds REFUNDS") == index.search("refunds")


def test_ties_are_ordered_by_id_and_k_cuts_the_list():
    index = Bm25(CHUNKS)
    assert index.search("refunds") == [("refunds#1", 0.7948), ("refunds#2", 0.7948), ("refunds#3", 0.7948)]
    assert index.search("refunds", k=2) == [("refunds#1", 0.7948), ("refunds#2", 0.7948)]


def test_chunks_without_any_query_word_are_left_out():
    index = Bm25(CHUNKS)
    assert index.search("my parcel has not arrived") == []
    assert index.search("the of and") == []


def test_a_longer_chunk_with_the_same_count_scores_lower():
    index = Bm25({"short": "refund policy", "long": "refund policy explained at great length here"})
    (first, first_score), (second, second_score) = index.search("refund")
    assert (first, second) == ("short", "long")
    assert first_score > second_score


def test_an_empty_corpus_finds_nothing():
    assert Bm25({}).search("anything") == []

from cache import Answer, SemanticCache

VECTORS = {"money back?": [1.0, 0.0], "a refund, please": [0.96, 0.28], "opening hours?": [0.0, 1.0]}


def test_other_words_for_the_same():
    cache = SemanticCache(VECTORS.__getitem__, lambda question: f"answer to {question}")
    assert cache.answer("money back?") == Answer("answer to money back?", False)
    assert cache.answer("a refund, please") == Answer("answer to money back?", True, 0.96)
    assert not cache.answer("opening hours?").cached

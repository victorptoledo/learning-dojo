import random
from collections import Counter

import pytest
from autocomplete import Autocomplete
from time_limit import time_limit


def random_word(rng, max_length, alphabet, min_length=1):
    return "".join(rng.choices(alphabet, k=rng.randint(min_length, max_length)))


def slow_suggest(words, prefix, k):
    hits = [word for word in words if word.startswith(prefix)]
    return sorted(hits, key=lambda word: (-words[word], word))[:k]


def slow_node_count(words):
    """The distinct prefixes of all words: the nodes a pruned trie must have."""
    return len({word[:end] for word in words for end in range(1, len(word) + 1)})


def test_random_operations_match_a_plain_dictionary():
    rng = random.Random(51)
    expected: Counter[str] = Counter()
    ac = Autocomplete()
    for step in range(4_000):
        word = random_word(rng, 5, "abc")
        if rng.randrange(4) == 0:
            assert ac.remove(word) is (word in expected), f"remove {word}"
            del expected[word]
        else:
            times = rng.randint(1, 3)
            expected[word] += times
            ac.add(word, times)
        prefix, k = random_word(rng, 3, "abc", min_length=0), rng.randrange(5)
        assert len(ac) == len(expected)
        assert ac.frequency(word) == expected[word]
        assert (word in ac) is (word in expected)
        assert ac.count_with_prefix(prefix) == sum(w.startswith(prefix) for w in expected), prefix
        assert ac.suggest(prefix, k) == slow_suggest(expected, prefix, k), (prefix, k)
        if step % 50 == 0:
            assert ac.node_count == slow_node_count(expected), "node count after pruning"


def test_prefixes_that_are_words_and_words_that_are_prefixes():
    ac = Autocomplete()
    for word in ("car", "cart", "carton"):
        ac.add(word)
    assert ac.node_count == 6
    assert ac.remove("cart")
    assert ac.node_count == 6, "carton still needs the t"
    assert "carton" in ac
    assert "cart" not in ac
    assert ac.remove("carton")
    assert ac.node_count == 3
    assert not ac.remove("carton")
    assert "ca" not in ac, "a prefix is not a word"
    assert ac.count_with_prefix("") == 1
    assert ac.count_with_prefix("x") == 0
    assert ac.suggest("x", 3) == []
    assert ac.suggest("", 10) == ["car"]


def test_bad_input_is_refused():
    ac = Autocomplete()
    with pytest.raises(ValueError):
        ac.add("")
    with pytest.raises(ValueError):
        ac.add("a", 0)
    with pytest.raises(ValueError):
        ac.remove("")
    with pytest.raises(ValueError):
        ac.suggest("a", -1)
    assert len(ac) == 0


def test_many_words_and_many_queries_are_fast():
    rng = random.Random(52)
    words = [random_word(rng, 12, "abcdefghijklmnopqrstuvwxyz") for _ in range(40_000)]
    ac = Autocomplete()
    with time_limit(6):
        for word in words:
            ac.add(word, rng.randint(1, 8))
        assert all(ac.count_with_prefix(word[:3]) > 0 for word in words)
        assert all(ac.suggest(word[:6], 5) for word in words if len(word) >= 6)
        frequencies = [ac.frequency(word) for word in ac.suggest("", 3)]
    assert len(ac) == len(set(words))
    assert len(frequencies) == 3
    assert frequencies == sorted(frequencies, reverse=True), "most frequent first"

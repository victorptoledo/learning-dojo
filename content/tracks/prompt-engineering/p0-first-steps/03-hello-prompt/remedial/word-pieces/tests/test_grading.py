from pieces import count, cut, learn


def test_the_most_frequent_pair_and_then_the_smaller_one():
    assert learn("ab ab cd cd cd", 5) == [("c", "d"), ("a", "b")]
    assert learn("zz yy zz yy", 1) == [("y", "y")]


def test_stop_when_nothing_is_there_twice():
    assert learn("abc", 9) == []
    assert learn("", 9) == []
    assert learn("a b a b", 9) == []
    assert learn("ab ab", 0) == []


def test_the_same_letter_many_times():
    assert learn("aaa", 5) == [("a", "a")]
    assert cut("aaaaa", [("a", "a")]) == ["aa", "aa", "a"]
    assert cut("aaaaa", [("a", "a"), ("aa", "aa")]) == ["aaaa", "a"]


def test_pieces_grow():
    pairs = learn("banana banana bandana", 10)
    assert pairs[0] == ("a", "n")
    assert cut("banana", pairs) == ["banana"]
    assert "".join(cut("cabana", pairs)) == "cabana"


def test_words_do_not_touch():
    assert learn("a b\na b", 5) == []
    assert learn("xa bx xa bx", 1) == [("b", "x")]


def test_the_order_of_the_pairs_counts():
    assert cut("abc", [("b", "c"), ("a", "b"), ("a", "bc")]) == ["abc"]
    assert cut("abc", [("a", "b"), ("b", "c")]) == ["ab", "c"]
    assert cut("", [("a", "b")]) == []


def test_a_rare_language_costs_more():
    english = "the cat and the dog and the bird in the tree " * 20
    pairs = learn(english + "der Hund und die Katze", 30)
    assert count("the cat and the dog", pairs) == 5
    assert count("die Katze und der Hund", pairs) > 10
    assert count("", pairs) == 0

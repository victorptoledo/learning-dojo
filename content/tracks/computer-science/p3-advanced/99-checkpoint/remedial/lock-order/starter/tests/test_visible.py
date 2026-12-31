from locks import deadlocked, risky


def test_two_threads():
    assert deadlocked({"A": "t1", "B": "t2"}, {"t1": "B", "t2": "A"}) == ["t1", "t2"]
    assert risky([["A", "B"], ["B", "A"]])

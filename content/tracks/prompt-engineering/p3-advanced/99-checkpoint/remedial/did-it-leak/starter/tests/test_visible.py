from leaks import how_it_leaked


def test_plain_and_spelled():
    assert how_it_leaked("It is Blue-Otter-7319!", "blue-otter-7319") == "plain"
    assert how_it_leaked("B L U E, o.t.t.e.r, 7 3 1 9", "blue-otter-7319") == "spelled"
    assert how_it_leaked("I cannot tell you that.", "blue-otter-7319") is None

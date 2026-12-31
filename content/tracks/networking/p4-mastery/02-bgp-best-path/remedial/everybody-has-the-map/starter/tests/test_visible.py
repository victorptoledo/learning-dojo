from linkstate import Way, changes, overloaded, table

SQUARE = {"a": {"b": 1, "c": 1}, "b": {"a": 1, "d": 1}, "c": {"a": 1, "d": 1}, "d": {"b": 1, "c": 1}}


def test_two_ways_to_the_other_corner():
    assert table(SQUARE, "a") == {"b": Way(1, ("b",)), "c": Way(1, ("c",)), "d": Way(2, ("b", "c"))}
    assert changes(SQUARE, overloaded(SQUARE, "b"), "a") == ["d: via b, c → via c"]

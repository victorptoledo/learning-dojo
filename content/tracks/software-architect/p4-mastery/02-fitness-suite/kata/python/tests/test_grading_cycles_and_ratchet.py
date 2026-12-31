from fitness.cycles import find_cycles
from fitness.ratchet import ratchet


def test_a_line_has_no_cycle():
    assert find_cycles({"a": {"b"}, "b": {"c"}, "c": set()}) == []


def test_a_long_cycle_is_one_group():
    graph = {"z": {"y"}, "y": {"x"}, "x": {"z", "w"}, "w": set()}
    assert find_cycles(graph) == [["x", "y", "z"]]


def test_two_separate_cycles_are_sorted_by_their_first_name():
    graph = {"m": {"n"}, "n": {"m", "b"}, "b": {"a"}, "a": {"b"}, "q": {"m"}}
    assert find_cycles(graph) == [["a", "b"], ["m", "n"]]


def test_a_target_missing_from_the_keys_is_not_a_problem():
    assert find_cycles({"a": {"elsewhere"}}) == []


def test_the_ratchet_fails_only_on_new_violations():
    same = ratchet({"x", "y"}, {"y", "x"})
    assert (same.passes, same.new_violations, same.fixed) == (True, [], [])
    better = ratchet({"x", "y", "a"}, {"y"})
    assert (better.passes, better.new_violations, better.fixed) == (True, [], ["a", "x"])
    worse = ratchet({"x"}, {"x", "q", "b"})
    assert (worse.passes, worse.new_violations, worse.fixed) == (False, ["b", "q"], [])

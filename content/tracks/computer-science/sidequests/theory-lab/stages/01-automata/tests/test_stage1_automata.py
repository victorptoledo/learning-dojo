"""Stage 1 contract: deterministic finite automata, products, emptiness, equivalence, minimisation."""

import pytest

from theory import DFA


def mod3():
    """Binary numbers divisible by 3: the state is the value so far, modulo 3."""
    delta = {(r, b): (2 * r + int(b)) % 3 for r in range(3) for b in "01"}
    return DFA({0, 1, 2}, "01", delta, 0, {0})


def even_ones():
    delta = {
        ("even", "0"): "even",
        ("even", "1"): "odd",
        ("odd", "0"): "odd",
        ("odd", "1"): "even",
    }
    return DFA({"even", "odd"}, "01", delta, "even", {"even"})


def ends_with_1():
    delta = {(s, b): b for s in ("start", "0", "1") for b in "01"}
    return DFA({"start", "0", "1"}, "01", delta, "start", {"1"})


def test_accepts():
    dfa = mod3()
    assert [n for n in range(20) if dfa.accepts(format(n, "b"))] == [
        0,
        3,
        6,
        9,
        12,
        15,
        18,
    ]
    assert dfa.accepts("")
    with pytest.raises(ValueError):
        dfa.accepts("102")


def test_the_automaton_is_checked():
    with pytest.raises(ValueError, match="no transition from 'b' on '1'"):
        DFA(
            {"a", "b"},
            "01",
            {("a", "0"): "a", ("a", "1"): "b", ("b", "0"): "a"},
            "a",
            set(),
        )
    with pytest.raises(ValueError):
        DFA({"a"}, "0", {("a", "0"): "a"}, "z", set())
    with pytest.raises(ValueError):
        DFA({"a"}, "0", {("a", "0"): "a"}, "a", {"z"})


def test_reachable():
    delta = {("a", "0"): "a", ("b", "0"): "a"}
    assert DFA({"a", "b"}, "0", delta, "a", set()).reachable() == {"a"}


def test_products():
    both = mod3().product(even_ones(), "and")
    either = mod3().product(even_ones(), "or")
    only = mod3().product(even_ones(), "diff")
    for n in range(64):
        word = format(n, "b")
        a, b = n % 3 == 0, word.count("1") % 2 == 0
        assert both.accepts(word) == (a and b)
        assert either.accepts(word) == (a or b)
        assert only.accepts(word) == (a and not b)
    assert len(both.states) == 6


def test_products_need_the_same_alphabet():
    other = DFA({0}, "ab", {(0, "a"): 0, (0, "b"): 0}, 0, {0})
    with pytest.raises(ValueError):
        mod3().product(other, "and")


def test_shortest_word_and_emptiness():
    assert mod3().shortest_accepted() == ""
    assert ends_with_1().shortest_accepted() == "1"
    assert mod3().product(ends_with_1(), "and").shortest_accepted() == "11"
    assert mod3().product(mod3(), "diff").is_empty()
    assert not ends_with_1().is_empty()


def test_equivalence():
    assert mod3().equivalent(mod3())
    assert not mod3().equivalent(even_ones())
    # A clumsy automaton for "even number of ones" with duplicated states.
    delta = {
        ("e1", "0"): "e2", ("e1", "1"): "o1",
        ("e2", "0"): "e1", ("e2", "1"): "o2",
        ("o1", "0"): "o2", ("o1", "1"): "e2",
        ("o2", "0"): "o1", ("o2", "1"): "e1",
    }  # fmt: skip
    clumsy = DFA({"e1", "e2", "o1", "o2"}, "01", delta, "e1", {"e1", "e2"})
    assert clumsy.equivalent(even_ones())


def test_minimize_merges_equivalent_states_and_drops_unreachable_ones():
    delta = {
        ("e1", "0"): "e2", ("e1", "1"): "o1",
        ("e2", "0"): "e1", ("e2", "1"): "o2",
        ("o1", "0"): "o2", ("o1", "1"): "e2",
        ("o2", "0"): "o1", ("o2", "1"): "e1",
        ("dead", "0"): "dead", ("dead", "1"): "dead",
    }  # fmt: skip
    clumsy = DFA({"e1", "e2", "o1", "o2", "dead"}, "01", delta, "e1", {"e1", "e2"})
    small = clumsy.minimize()
    assert small.states == {0, 1}
    assert small.start == 0
    assert small.accepting == {0}
    assert small.delta == {(0, "0"): 0, (0, "1"): 1, (1, "0"): 1, (1, "1"): 0}
    assert small.equivalent(clumsy)


def test_a_minimal_automaton_stays_the_same_size():
    assert len(mod3().minimize().states) == 3
    assert len(ends_with_1().minimize().states) == 2

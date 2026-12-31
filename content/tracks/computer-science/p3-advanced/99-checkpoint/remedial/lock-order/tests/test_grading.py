import random

import pytest

from locks import deadlocked, risky, safe_order


def test_a_queue_is_no_deadlock():
    assert deadlocked({"A": "t1", "B": "t2"}, {"t2": "A", "t3": "B"}) == []
    assert deadlocked({}, {"t1": "A"}) == []
    assert deadlocked({"A": "t1"}, {}) == []


def test_circles_and_everybody_behind_them():
    holds = {"A": "t1", "B": "t2", "C": "t3", "D": "t4", "E": "t5"}
    waits = {"t1": "B", "t2": "C", "t3": "A", "t4": "A", "t6": "D", "t7": "E"}
    assert deadlocked(holds, waits) == ["t1", "t2", "t3", "t4", "t6"]
    assert deadlocked({"A": "t1"}, {"t1": "A"}) == ["t1"]


def test_two_circles_at_once():
    holds = {"A": "a", "B": "b", "C": "c", "D": "d"}
    waits = {"a": "B", "b": "A", "c": "D", "d": "C"}
    assert deadlocked(holds, waits) == ["a", "b", "c", "d"]


def test_a_long_queue():
    size = 1_000
    holds = {f"L{i}": f"t{i}" for i in range(size)}
    waits = {f"t{i}": f"L{i + 1}" for i in range(size - 1)}
    assert deadlocked(holds, waits) == []
    assert len(deadlocked(holds, {**waits, f"t{size - 1}": "L0"})) == size


def test_programs_that_could_meet():
    assert not risky([["A", "B"], ["A", "B"], ["B", "C"]])
    assert risky([["A", "B"], ["B", "C"], ["C", "A"]])
    assert risky([["A", "X", "B"], ["B", "Y", "A"]])
    assert risky([["Q"], ["A", "B"], ["B", "A"]])
    assert not risky([])


def test_the_safe_order():
    assert safe_order([["C", "A"], ["B"]]) == ["B", "C", "A"]
    assert safe_order([["log", "db"], ["cache", "log"], ["cache", "db"]]) == ["cache", "log", "db"]
    assert safe_order([]) == []
    with pytest.raises(ValueError):
        safe_order([["A", "B"], ["B", "A"]])


def test_every_program_follows_the_order():
    rng = random.Random(5)
    for _ in range(100):
        locks = [f"L{i}" for i in range(12)]
        rng.shuffle(locks)
        programs = [sorted(rng.sample(locks, 4), key=locks.index) for _ in range(8)]
        order = safe_order(programs)
        assert sorted(order) == sorted({lock for program in programs for lock in program})
        for program in programs:
            assert sorted(program, key=order.index) == program

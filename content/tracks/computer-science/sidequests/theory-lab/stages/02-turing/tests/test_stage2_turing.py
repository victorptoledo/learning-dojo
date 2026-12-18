"""Stage 2 contract: a Turing machine simulator with a step limit, and a machine of your own."""

import pytest

from theory import BINARY_INCREMENT, Run, TuringMachine

UNARY_ADD = """
# 111+11 -> 11111: turn the + into a 1, then drop one 1 at the end
q0 1 -> q0 1 R
q0 + -> q1 1 R
q1 1 -> q1 1 R
q1 _ -> q2 _ L
q2 1 -> halt _ S
"""

BUSY_BEAVER = """
q0 _ -> q1 1 R
q0 1 -> q1 1 L
q1 _ -> q0 1 L
q1 1 -> halt 1 R
"""


def test_unary_addition():
    assert TuringMachine(UNARY_ADD).run("111+11") == Run("accepted", 8, "11111", 5)


def test_the_two_state_busy_beaver():
    run = TuringMachine(BUSY_BEAVER).run("")
    assert (run.status, run.steps, run.tape) == ("accepted", 6, "1111")


def test_no_rule_rejects():
    run = TuringMachine(UNARY_ADD).run("11x1")
    assert (run.status, run.steps, run.head) == ("rejected", 2, 2)


def test_a_machine_that_never_halts_hits_the_limit():
    forever = TuringMachine("q0 _ -> q0 _ R\n")
    assert forever.run("", max_steps=500) == Run("limit", 500, "", 500)


def test_comments_blank_lines_and_other_names():
    tm = TuringMachine(
        "start a -> done b S  # one step\n\n",
        start="start",
        accept=("done",),
        blank=".",
    )
    assert tm.run("a") == Run("accepted", 1, "b", 0)


@pytest.mark.parametrize(
    ("rules", "message"),
    [
        ("q0 1 q1 1 R", "line 1"),
        ("q0 1 -> q1 1 X", "line 1: move"),
        ("\nq0 11 -> q1 1 R", "line 2"),
        ("q0 1 -> q1 1 R\nq0 1 -> q0 0 L", "line 2: a second rule"),
    ],
)
def test_bad_rules_name_the_line(rules, message):
    with pytest.raises(ValueError, match=message):
        TuringMachine(rules)


@pytest.mark.parametrize(
    ("number", "expected"), [(0, 1), (1, 2), (5, 6), (7, 8), (11, 12), (255, 256)]
)
def test_your_binary_increment_machine(number, expected):
    run = TuringMachine(BINARY_INCREMENT).run(format(number, "b"))
    assert run.status == "accepted"
    assert run.tape == format(expected, "b")

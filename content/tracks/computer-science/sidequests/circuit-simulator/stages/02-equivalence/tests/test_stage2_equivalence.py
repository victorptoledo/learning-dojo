"""Stage 2 contract: truth_table, equivalent and to_nand."""

import pytest

from circuit import CircuitError, parse

FULL_ADDER = """input a b cin
output sum cout
x1 = XOR a b
sum = XOR x1 cin
c1 = AND a b
c2 = AND x1 cin
cout = OR c1 c2
"""

# The same adder from a majority function and a three-input XOR.
OTHER_ADDER = """input cin b a
output cout sum
sum = XOR a b cin
ab = AND a b
ac = AND a cin
bc = AND b cin
cout = OR ab ac bc
"""


def test_truth_table_in_counting_order():
    table = parse("input a b\noutput y z\ny = AND a b\nz = NOR a b\n").truth_table()
    assert table == [((0, 0), (0, 1)), ((0, 1), (0, 0)), ((1, 0), (0, 0)), ((1, 1), (1, 0))]


def test_equivalent_circuits_with_names_in_another_order():
    assert parse(FULL_ADDER).equivalent(parse(OTHER_ADDER)) is None
    assert parse(OTHER_ADDER).equivalent(parse(FULL_ADDER)) is None


def test_the_first_difference_is_returned():
    broken = OTHER_ADDER.replace("cout = OR ab ac bc", "cout = OR ab ac")
    assert parse(FULL_ADDER).equivalent(parse(broken)) == {"a": 0, "b": 1, "cin": 1}


def test_de_morgan():
    left = parse("input a b\noutput y\nn = AND a b\ny = NOT n\n")
    right = parse("input a b\noutput y\nna = NOT a\nnb = NOT b\ny = OR na nb\n")
    assert left.equivalent(right) is None


def test_different_interfaces_cannot_be_compared():
    with pytest.raises(CircuitError) as caught:
        parse("input a b\noutput y\ny = AND a b\n").equivalent(parse("input a c\noutput y\ny = AND a c\n"))
    assert caught.value.problems == ["the circuits have different inputs or outputs"]


SAMPLES = [
    FULL_ADDER,
    OTHER_ADDER,
    "input a\noutput y\ny = NOT a\n",
    "input a b c\noutput y\ny = NOR a b c\n",
    "input a b c d\noutput p q\np = XOR a b c d\nq = AND a b c d\n",
    "input a b\noutput a y\ny = OR a b\n",
    # signal names a naive converter might reuse
    "input n1 n2\noutput nand1 x\nnand1 = AND n1 n2\nx = XOR n1 nand1\n",
]


@pytest.mark.parametrize("text", SAMPLES)
def test_to_nand_is_equivalent_and_only_nand(text):
    original = parse(text)
    converted = original.to_nand()
    assert converted.inputs == original.inputs
    assert converted.outputs == original.outputs
    assert {gate.kind for gate in converted.gates.values()} <= {"NAND"}
    assert original.equivalent(converted) is None


def test_to_nand_leaves_the_original_alone():
    original = parse(FULL_ADDER)
    original.to_nand()
    assert {gate.kind for gate in original.gates.values()} == {"XOR", "AND", "OR"}

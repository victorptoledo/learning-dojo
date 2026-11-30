"""Stage 1 contract: parse() a netlist with every problem at once, evaluate() its outputs."""

import itertools

import pytest

from circuit import CircuitError, parse

FULL_ADDER = """
# a full adder
input a b cin
output sum cout
x1 = XOR a b
sum = XOR x1 cin
c1 = AND a b
c2 = AND x1 cin
cout = OR c1 c2
"""


def problems(text: str) -> list[str]:
    with pytest.raises(CircuitError) as caught:
        parse(text)
    return caught.value.problems


def test_the_full_adder_adds():
    adder = parse(FULL_ADDER)
    assert adder.inputs == ["a", "b", "cin"]
    assert adder.outputs == ["sum", "cout"]
    for a, b, cin in itertools.product((0, 1), repeat=3):
        total = a + b + cin
        assert adder.evaluate({"a": a, "b": b, "cin": cin}) == {"sum": total % 2, "cout": total // 2}


def test_outputs_come_in_output_order():
    result = parse(FULL_ADDER).evaluate({"a": 1, "b": 1, "cin": 1})
    assert list(result) == ["sum", "cout"]


def test_gates_in_any_order_and_several_io_lines():
    circuit = parse("output y\ny = NOT m\ninput a\nm = NAND a b c  # three inputs\ninput b c\n")
    assert circuit.inputs == ["a", "b", "c"]
    assert circuit.evaluate({"a": 1, "b": 1, "c": 1}) == {"y": 1}
    assert circuit.evaluate({"a": 1, "b": 0, "c": 1}) == {"y": 0}


@pytest.mark.parametrize(
    ("gate", "table"),
    [
        ("AND", [0, 0, 0, 1]),
        ("OR", [0, 1, 1, 1]),
        ("XOR", [0, 1, 1, 0]),
        ("NAND", [1, 1, 1, 0]),
        ("NOR", [1, 0, 0, 0]),
    ],
)
def test_two_input_gates(gate, table):
    circuit = parse(f"input a b\noutput y\ny = {gate} a b\n")
    got = [circuit.evaluate({"a": a, "b": b})["y"] for a, b in itertools.product((0, 1), repeat=2)]
    assert got == table


def test_xor_of_many_is_odd_parity():
    circuit = parse("input a b c d\noutput p\np = XOR a b c d\n")
    for bits in itertools.product((0, 1), repeat=4):
        assert circuit.evaluate(dict(zip("abcd", bits)))["p"] == sum(bits) % 2


def test_an_output_can_be_an_input_passed_through():
    circuit = parse("input a b\noutput a y\ny = AND a b\n")
    assert circuit.evaluate({"a": 1, "b": 0}) == {"a": 1, "y": 0}


def test_line_problems():
    text = "input a b\noutput y\ny = MUX a b\nz AND a b\nn = NOT a b\nm = AND a\na = NOT b\ny2 = OR a b\ny2 = AND a b\n"
    assert problems(text) == [
        "line 3: unknown gate 'MUX'",
        "line 4: expected 'NAME = GATE INPUTS...'",
        "line 5: NOT takes 1 input",
        "line 6: AND takes 2 or more inputs",
        "line 7: 'a' is an input",
        "line 9: 'y2' is already defined on line 8",
        "output 'y' is never defined",
    ]


def test_unknown_signals_and_missing_lines():
    assert problems("x = AND p q\n") == [
        "line 1: unknown signal 'p'",
        "line 1: unknown signal 'q'",
        "no input line",
        "no output line",
    ]


def test_a_cycle_is_named_from_and_to_the_same_signal():
    text = "input a\noutput y\ny = AND a m\nm = OR n a\nn = NOT y\n"
    found = problems(text)
    assert len(found) == 1 and found[0].startswith("cycle: ")
    path = found[0][len("cycle: "):].split(" -> ")
    assert path[0] == path[-1]
    assert sorted(set(path)) == ["m", "n", "y"]
    for signal, source in zip(path, path[1:]):
        assert source in text.split(f"{signal} = ", 1)[1].splitlines()[0].split()


def test_a_cycle_is_only_reported_on_a_valid_netlist():
    assert problems("input a\noutput y\ny = AND a y\nz = FOO a\n") == ["line 4: unknown gate 'FOO'"]


def test_evaluate_problems_at_once():
    adder = parse(FULL_ADDER)
    with pytest.raises(CircuitError) as caught:
        adder.evaluate({"cin": 2, "zz": 1, "d": 0})
    assert caught.value.problems == [
        "missing input 'a'",
        "missing input 'b'",
        "unknown input 'd'",
        "unknown input 'zz'",
        "input 'cin' must be 0 or 1",
    ]

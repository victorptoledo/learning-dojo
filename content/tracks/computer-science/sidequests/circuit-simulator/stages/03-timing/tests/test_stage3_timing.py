"""Stage 3 contract: depth and critical_path with a delay of 1 per gate."""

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


def ripple_adder(bits: int) -> str:
    """A ripple-carry adder: a0..an-1 + b0..bn-1 -> s0..sn-1 and c<n>."""
    names = " ".join(f"a{i} b{i}" for i in range(bits))
    outputs = " ".join(f"s{i}" for i in range(bits)) + f" c{bits}"
    lines = [f"input {names} c0", f"output {outputs}"]
    for i in range(bits):
        lines += [
            f"x{i} = XOR a{i} b{i}",
            f"s{i} = XOR x{i} c{i}",
            f"g{i} = AND a{i} b{i}",
            f"p{i} = AND x{i} c{i}",
            f"c{i + 1} = OR g{i} p{i}",
        ]
    return "\n".join(lines) + "\n"


def test_inputs_have_no_delay():
    assert parse(FULL_ADDER).depth("cin") == 0


def test_the_full_adder_depths():
    adder = parse(FULL_ADDER)
    assert [adder.depth(name) for name in ("x1", "sum", "c1", "c2", "cout")] == [1, 2, 1, 2, 3]
    assert adder.depth() == 3


def test_the_carry_ripples():
    for bits in (1, 2, 4, 8):
        adder = parse(ripple_adder(bits))
        assert adder.depth(f"c{bits}") == 2 * bits + 1
        assert adder.depth("s0") == 2
        assert adder.depth() == 2 * bits + 1


def test_the_critical_path_of_the_carry():
    adder = parse(ripple_adder(2))
    assert adder.critical_path("c2") == ["a0", "x0", "p0", "c1", "p1", "c2"]


def test_ties_go_to_the_first_source_of_the_line():
    circuit = parse("input a b\noutput y\nm = AND a b\nn = OR b a\ny = XOR n m\n")
    assert circuit.critical_path("y") == ["b", "n", "y"]


def test_the_path_of_an_input_is_itself():
    assert parse(FULL_ADDER).critical_path("a") == ["a"]


def test_outputs_that_are_inputs_have_depth_0():
    assert parse("input a\noutput a\nx = NOT a\n").depth() == 0


def test_unknown_signals():
    adder = parse(FULL_ADDER)
    for call in (lambda: adder.depth("nope"), lambda: adder.critical_path("nope")):
        with pytest.raises(CircuitError) as caught:
            call()
        assert caught.value.problems == ["unknown signal 'nope'"]

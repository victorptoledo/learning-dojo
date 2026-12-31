import ast
from itertools import product
from pathlib import Path

import gates

BITS = (0, 1)
PAIRS = list(product(BITS, BITS))


def bits(number, size=4):
    return [number >> i & 1 for i in range(size)]


def number(bit_list):
    return sum(bit << i for i, bit in enumerate(bit_list))


def test_the_simple_gates():
    assert [gates.not_(a) for a in BITS] == [1, 0]
    assert [gates.and_(a, b) for a, b in PAIRS] == [0, 0, 0, 1]
    assert [gates.or_(a, b) for a, b in PAIRS] == [0, 1, 1, 1]
    assert [gates.xor(a, b) for a, b in PAIRS] == [0, 1, 1, 0]


def test_the_full_adder():
    for a, b, c in product(BITS, BITS, BITS):
        total, carry = gates.full_adder(a, b, c)
        assert total + 2 * carry == a + b + c


def test_every_sum_of_four_bits():
    for a, b, c in product(range(16), range(16), BITS):
        result, carry = gates.add(bits(a), bits(b), c)
        assert (number(result), len(result), carry) == ((a + b + c) % 16, 4, (a + b + c) // 16)
    assert gates.add([], []) == ([], 0)


def test_every_difference_of_four_bits():
    for a, b in product(range(16), range(16)):
        result, borrow = gates.subtract(bits(a), bits(b))
        assert (number(result), borrow) == ((a - b) % 16, int(b > a))


def test_large_numbers():
    result, carry = gates.add(bits(2**63 + 5, 64), bits(2**63 + 9, 64))
    assert (number(result), carry) == (14, 1)


def test_the_mux():
    for a, b in PAIRS:
        assert gates.mux(0, a, b) == a
        assert gates.mux(1, a, b) == b


def test_not_too_many_gates(monkeypatch):
    calls = []
    real = gates.nand
    monkeypatch.setattr(gates, "nand", lambda a, b: calls.append(1) or real(a, b))
    gates.xor(0, 1)
    assert 0 < len(calls) <= 5
    calls.clear()
    gates.full_adder(1, 0, 1)
    assert 0 < len(calls) <= 13


def test_nothing_but_nand():
    assert gates.not_(0) == 1
    forbidden = (ast.If, ast.IfExp, ast.BinOp, ast.BoolOp, ast.Compare, ast.UnaryOp, ast.While, ast.Match, ast.AugAssign, ast.Subscript)
    for item in ast.parse(Path(gates.__file__).read_text()).body:
        if isinstance(item, ast.FunctionDef) and item.name != "nand":
            body = [node for statement in item.body for node in ast.walk(statement)]
            for node in body:
                assert not isinstance(node, forbidden), f"{item.name} uses {type(node).__name__} in line {node.lineno}"

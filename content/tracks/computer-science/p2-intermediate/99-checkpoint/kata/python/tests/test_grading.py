import random
import time

import pytest
from bytecode import CompileError, Instr, Op, VmError
from compiler import compile_program
from vm import run

MIN = -(2**63)
MAX = 2**63 - 1


def code(text):
    """Bytecode from a text such as "PUSH 1, PRINT"."""
    instructions = [part.split() for part in text.split(",") if part.strip()]
    return [Instr(Op[op], *map(int, arg)) for op, *arg in instructions]


def out(program):
    return run(compile_program(program))


# ---- bytecode ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "source, expected",
    [
        ("print 7 - 2 - 1", "PUSH 7, PUSH 2, SUB, PUSH 1, SUB, PRINT"),
        ("print (1 + 2) * 3", "PUSH 1, PUSH 2, ADD, PUSH 3, MUL, PRINT"),
        ("print --4 % 3", "PUSH 4, NEG, NEG, PUSH 3, MOD, PRINT"),
        (
            "let x = 5; let y = 6\nx = y - x; print x",
            "PUSH 5, STORE 0, PUSH 6, STORE 1, LOAD 1, LOAD 0, SUB, STORE 0, LOAD 0, PRINT",
        ),
        ("print 1 + 2 <= 3 * 4", "PUSH 1, PUSH 2, ADD, PUSH 3, PUSH 4, MUL, LE, PRINT"),
        (
            "let i = 0\nwhile i < 3 {\n  print i\n  i = i + 1\n}\n",
            "PUSH 0, STORE 0, LOAD 0, PUSH 3, LT, JUMP_IF_ZERO 13,"
            "LOAD 0, PRINT, LOAD 0, PUSH 1, ADD, STORE 0, JUMP 2",
        ),
        (
            "if 1 { print 10 } else { print 20 }",
            "PUSH 1, JUMP_IF_ZERO 5, PUSH 10, PRINT, JUMP 7, PUSH 20, PRINT",
        ),
        ("if 0 { print 10 }\nprint 30", "PUSH 0, JUMP_IF_ZERO 4, PUSH 10, PRINT, PUSH 30, PRINT"),
        ("", ""),
        ("\n\n  # just a comment\n;;\n", ""),
        ("print 1 # one\n", "PUSH 1, PRINT"),
        (f"print {MAX}", f"PUSH {MAX}, PRINT"),
    ],
)
def test_bytecode(source, expected):
    assert compile_program(source) == code(expected)


@pytest.mark.parametrize(
    "symbol, op", [("<", "LT"), ("<=", "LE"), (">", "GT"), (">=", "GE"), ("==", "EQ"), ("!=", "NE")]
)
def test_comparisons_compile_to_one_instruction_each(symbol, op):
    assert compile_program(f"print 1 {symbol} 2") == code(f"PUSH 1, PUSH 2, {op}, PRINT")


# ---- running ----------------------------------------------------------------------------


def test_division_truncates_towards_zero():
    assert out("print -7 / 2; print -7 % 2; print 7 / 2; print 7 % -2; print 7 / -2") == [
        -3,
        -1,
        3,
        1,
        -3,
    ]


def test_arithmetic_wraps_at_64_bits():
    assert out(f"print 2000000000 * 2; print {MAX} + 1; print -{MAX} - 2") == [
        4_000_000_000,
        MIN,
        MAX,
    ]
    assert out(
        f"let min = -{MAX} - 1; print -min; print min / -1; print min % -1; print min * -1"
    ) == [
        MIN,
        MIN,
        0,
        MIN,
    ]


def test_division_is_exact_for_large_numbers():
    assert out(f"print {MAX} / 3; print -{MAX} / 10; print {MAX} % 1000") == [
        3074457345618258602,
        -922337203685477580,
        807,
    ]


def test_comparisons_produce_one_or_zero():
    program = "print 1 < 2; print 2 < 1; print 2 <= 2; print 3 > 2; print 3 >= 4; print 5 == 5; print 5 != 6"
    printed = out(program)
    assert printed == [1, 0, 1, 1, 0, 1, 1]
    assert {type(value) for value in printed} == {int}


def test_else_if_chains():
    program = """
        let n = 0
        while n < 4 {
            if n == 0 { print 100 } else if n == 1 { print 200 } else { print n }
            n = n + 1
        }
    """
    assert out(program) == [100, 200, 2, 3]


def test_fibonacci():
    # `let t` inside the loop body is compiled once, so it is fine to run it many times
    program = """
        let a = 0
        let b = 1
        let n = 0
        while n < 10 {
            print a
            let t = 0
            t = a + b; a = b; b = t
            n = n + 1
        }
    """
    assert out(program) == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


def test_euclid_gcd_and_nested_loops():
    gcd = """
        let a = 1071
        let b = 462
        while b != 0 { let t = b; b = a % b; a = t }
        print a
    """
    assert out(gcd) == [21]
    primes = """
        let n = 2
        while n < 30 {
            let d = 2
            let prime = 1
            while d * d <= n {
                if n % d == 0 { prime = 0 }
                d = d + 1
            }
            if prime { print n }
            n = n + 1
        }
    """
    assert out(primes) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


# ---- errors -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "source, line",
    [
        ("print x", 1),
        ("let a = 1\nprint a + b", 2),
        ("let a = 1\n\nlet a = 2", 3),
        ("let x = x + 1", 1),
        ("y = 3", 1),
        ("print (1 + 2", 1),
        ("print 1 +\nprint 2", 1),
        ("while 1 { print 1", 1),
        ("if 1 { print 1 }\nelse { print 2 }", 2),
        ("print 1 2", 1),
        ("let = 4", 1),
        ("print 1 < 2 < 3", 1),
        ("\n\nprint 1 & 2", 3),
        ("print 9223372036854775808", 1),
        ("let print = 1", 1),
        ("}", 1),
    ],
)
def test_compile_errors_report_the_line(source, line):
    with pytest.raises(CompileError, match=rf"^line {line}: ") as error:
        compile_program(source)
    assert error.value.line == line


def test_division_by_zero_is_a_vm_error():
    for program in ["let z = 0\nprint 1 / z", "print 5 % (2 - 2)"]:
        with pytest.raises(VmError):
            out(program)


def test_endless_loops_hit_the_step_limit():
    with pytest.raises(VmError):
        run(compile_program("while 1 { }"), 1_000)
    assert run(code("PUSH 1, PRINT"), 2) == [1]
    with pytest.raises(VmError):
        run(code("PUSH 1, PRINT"), 1)


@pytest.mark.parametrize(
    "broken", ["ADD", "PUSH 1, ADD", "PRINT", "STORE 0", "NEG", "JUMP 5", "PUSH 0, JUMP_IF_ZERO -1"]
)
def test_the_machine_rejects_broken_bytecode(broken):
    with pytest.raises(VmError):
        run(code(broken))


def test_handwritten_bytecode_runs():
    assert run(code("JUMP 1")) == []
    countdown = (
        "PUSH 3, STORE 0, LOAD 0, JUMP_IF_ZERO 11, LOAD 0, PRINT,"
        "LOAD 0, PUSH 1, SUB, STORE 0, JUMP 2"
    )
    assert run(code(countdown)) == [3, 2, 1]


def wrap(value):
    return (value + 2**63) % 2**64 - 2**63


def random_expression(rng, depth):
    """The text of a random expression and its value."""
    if depth == 0 or rng.randrange(4) == 0:
        value = rng.randrange(50)
        return str(value), value
    left, a = random_expression(rng, depth - 1)
    operator = rng.choice(["-", "+", "-", "*", "<"])
    if operator == "-" and rng.random() < 0.3:
        return f"-({left})", wrap(-a)
    right, b = random_expression(rng, depth - 1)
    value = {"+": a + b, "-": a - b, "*": a * b, "<": int(a < b)}[operator]
    return f"({left} {operator} {right})", wrap(value)


def test_random_expressions():
    rng = random.Random(64)
    for _ in range(500):
        text, value = random_expression(rng, 4)
        assert out(f"print {text}") == [value], text


def test_a_long_loop_runs_quickly():
    program = """
        let i = 0
        let sum = 0
        while i < 100000 { sum = sum + i % 7; i = i + 1 }
        print sum
    """
    started = time.perf_counter()
    assert out(program) == [sum(k % 7 for k in range(100_000))]
    assert time.perf_counter() - started < 15

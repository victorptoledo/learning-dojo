"""Runs stack-machine bytecode."""

import operator
from collections.abc import Sequence

from bytecode import Instr, Op, VmError


def run(code: Sequence[Instr], max_steps: int = 100_000_000) -> list[int]:
    """The values that the program prints."""
    stack: list[int] = []
    slots: dict[int, int] = {}
    output: list[int] = []

    def pop() -> int:
        if not stack:
            raise VmError("the stack is empty")
        return stack.pop()

    pc = steps = 0
    while pc != len(code):
        if not 0 <= pc < len(code):
            raise VmError(f"jump outside the program: {pc}")
        if steps == max_steps:
            raise VmError(f"no end after {max_steps} instructions")
        steps += 1
        op, arg = code[pc]
        pc += 1
        match op:
            case Op.PUSH:
                stack.append(arg)
            case Op.LOAD:
                stack.append(slots.get(arg, 0))
            case Op.STORE:
                slots[arg] = pop()
            case Op.JUMP:
                pc = arg
            case Op.JUMP_IF_ZERO:
                if pop() == 0:
                    pc = arg
            case Op.NEG:
                stack.append(_wrap(-pop()))
            case Op.PRINT:
                output.append(pop())
            case _:
                b, a = pop(), pop()
                stack.append(_wrap(BINARY[op](a, b)))
    return output


def _wrap(value: int) -> int:
    """The value as a signed 64-bit integer."""
    return (value + 2**63) % 2**64 - 2**63


def _divide(a: int, b: int) -> int:
    """Division that truncates towards zero."""
    if b == 0:
        raise VmError("division by zero")
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


BINARY = {
    Op.ADD: operator.add,
    Op.SUB: operator.sub,
    Op.MUL: operator.mul,
    Op.DIV: _divide,
    Op.MOD: lambda a, b: a - b * _divide(a, b),
    Op.LT: operator.lt,
    Op.LE: operator.le,
    Op.GT: operator.gt,
    Op.GE: operator.ge,
    Op.EQ: operator.eq,
    Op.NE: operator.ne,
}

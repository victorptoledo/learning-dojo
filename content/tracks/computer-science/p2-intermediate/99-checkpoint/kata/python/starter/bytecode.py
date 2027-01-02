"""The instructions of the stack machine, and the errors of the compiler and the machine."""

from enum import Enum, auto
from typing import NamedTuple


class Op(Enum):
    PUSH = auto()  # push arg
    LOAD = auto()  # push the value of variable slot arg
    STORE = auto()  # pop a value into variable slot arg
    ADD = auto()  # pop b, pop a, push a + b; the same for the next ten
    SUB = auto()
    MUL = auto()
    DIV = auto()
    MOD = auto()
    LT = auto()  # the comparisons push 1 if they hold, else 0
    LE = auto()
    GT = auto()
    GE = auto()
    EQ = auto()
    NE = auto()
    NEG = auto()  # pop a, push -a
    PRINT = auto()  # pop a value and append it to the output
    JUMP = auto()  # continue at instruction arg
    JUMP_IF_ZERO = auto()  # pop a value; if it is 0, continue at instruction arg


class Instr(NamedTuple):
    """One instruction; `arg` is 0 for instructions that take no argument."""

    op: Op
    arg: int = 0

    def __repr__(self) -> str:
        takes_arg = self.op in (Op.PUSH, Op.LOAD, Op.STORE, Op.JUMP, Op.JUMP_IF_ZERO)
        return f"{self.op.name} {self.arg}" if takes_arg else self.op.name


class CompileError(Exception):
    """A lexical, syntax or name error, with the 1-based line where it was found."""

    def __init__(self, message: str, line: int) -> None:
        super().__init__(f"line {line}: {message}")
        self.line = line


class VmError(Exception):
    """The program failed while running: a division by zero, a broken stack, too many steps."""

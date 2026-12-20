"""Formulas as expression trees: each kind of expression is its own class (Interpreter)."""

import re
from abc import ABC, abstractmethod
from collections.abc import Callable

from ranges import Range

_REF = re.compile(r"[A-Z][1-9][0-9]?")

Lookup = Callable[[str], float]


class Expr(ABC):
    @abstractmethod
    def eval(self, cells: Lookup) -> float: ...

    @abstractmethod
    def refs(self) -> set[str]: ...


class Num(Expr):
    def __init__(self, value: float) -> None:
        self.value = value

    def eval(self, cells: Lookup) -> float:
        return self.value

    def refs(self) -> set[str]:
        return set()


class Ref(Expr):
    def __init__(self, name: str) -> None:
        self.name = name

    def eval(self, cells: Lookup) -> float:
        return cells(self.name)

    def refs(self) -> set[str]:
        return {self.name}


class Binary(Expr):
    def __init__(self, op: str, left: Expr, right: Expr) -> None:
        self.op, self.left, self.right = op, left, right

    def eval(self, cells: Lookup) -> float:
        a, b = self.left.eval(cells), self.right.eval(cells)
        match self.op:
            case "+":
                return a + b
            case "-":
                return a - b
            case "*":
                return a * b
            case _:
                return a / b

    def refs(self) -> set[str]:
        return self.left.refs() | self.right.refs()


class Sum(Expr):
    def __init__(self, cells: Range) -> None:
        self.range = cells

    def eval(self, cells: Lookup) -> float:
        return sum(cells(name) for name in self.range)

    def refs(self) -> set[str]:
        return set(self.range)


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0

    def error(self) -> ValueError:
        return ValueError(
            f"cannot read the formula {self.text!r} at position {self.pos}"
        )

    def skip(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos] == " ":
            self.pos += 1

    def peek(self) -> str:
        self.skip()
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def expect(self, c: str) -> None:
        if self.peek() != c:
            raise self.error()
        self.pos += 1

    def expr(self) -> Expr:
        left = self.term()
        while self.peek() in ("+", "-"):
            op = self.text[self.pos]
            self.pos += 1
            left = Binary(op, left, self.term())
        return left

    def term(self) -> Expr:
        left = self.factor()
        while self.peek() in ("*", "/"):
            op = self.text[self.pos]
            self.pos += 1
            left = Binary(op, left, self.factor())
        return left

    def factor(self) -> Expr:
        c = self.peek()
        if c == "(":
            self.pos += 1
            inner = self.expr()
            self.expect(")")
            return inner
        if c.isdigit():
            match = re.compile(r"[0-9]+(\.[0-9]+)?").match(self.text, self.pos)
            assert match
            end = match.end()
            if end < len(self.text) and self.text[end] == ".":
                self.pos = end
                raise self.error()
            self.pos = end
            return Num(float(match[0]))
        if self.text.startswith("SUM(", self.pos):
            self.pos += 4
            first = self.ref()
            self.expect(":")
            last = self.ref()
            self.expect(")")
            return Sum(Range.parse(f"{first}:{last}"))
        return Ref(self.ref())

    def ref(self) -> str:
        self.skip()
        end = self.pos
        while end < len(self.text) and self.text[end].isalnum():
            end += 1
        name = self.text[self.pos : end]
        if not _REF.fullmatch(name):
            raise self.error()
        self.pos = end
        return name


def parse(text: str) -> Expr:
    """Turns formula text (without the leading '=') into an expression tree."""
    parser = _Parser(text)
    expr = parser.expr()
    parser.skip()
    if parser.pos != len(text):
        raise parser.error()
    return expr

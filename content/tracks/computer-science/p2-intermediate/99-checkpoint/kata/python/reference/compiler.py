"""Compiles a small imperative language to stack-machine bytecode."""

import re
from typing import NamedTuple

from bytecode import CompileError, Instr, Op


def compile_program(source: str) -> list[Instr]:
    """The bytecode of a program."""
    compiler = _Compiler(_tokenize(source))
    compiler.statements()
    return compiler.code


KEYWORDS = {"let", "print", "while", "if", "else"}
SUMS = {"+": Op.ADD, "-": Op.SUB}
PRODUCTS = {"*": Op.MUL, "/": Op.DIV, "%": Op.MOD}
COMPARISONS = {"<": Op.LT, "<=": Op.LE, ">": Op.GT, ">=": Op.GE, "==": Op.EQ, "!=": Op.NE}
TOKEN = re.compile(
    r"(?P<skip>[ \t\r]+|#[^\n]*)|(?P<newline>\n)|(?P<number>[0-9]+)"
    r"|(?P<name>[A-Za-z_][A-Za-z0-9_]*)|(?P<symbol>[<>=!]=|[-+*/%<>=(){};])"
)


class Token(NamedTuple):
    kind: str  # number, name, symbol (also for keywords), newline or end
    text: str
    line: int


def _tokenize(source: str) -> list[Token]:
    tokens = []
    line = 1
    pos = 0
    while pos < len(source):
        match = TOKEN.match(source, pos)
        if match is None:
            raise CompileError(f"unexpected character {source[pos]!r}", line)
        kind, text = match.lastgroup, match.group()
        if kind == "number" and int(text) >= 2**63:
            raise CompileError(f"number too large: {text}", line)
        if kind != "skip":
            tokens.append(Token("symbol" if text in KEYWORDS else kind, text, line))
        line += kind == "newline"
        pos = match.end()
    return [*tokens, Token("end", "", line)]


class _Compiler:
    """A recursive-descent parser that emits code while it recognises each rule."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.next = 0
        self.code: list[Instr] = []
        self.slots: dict[str, int] = {}

    def peek(self) -> Token:
        return self.tokens[self.next]

    def at(self, *texts: str) -> bool:
        return self.peek().kind == "symbol" and self.peek().text in texts

    def accept(self, *texts: str) -> str | None:
        """Takes the next token if it is one of these symbols or keywords."""
        return self.take("symbol").text if self.at(*texts) else None

    def expect(self, text: str) -> None:
        if not self.accept(text):
            raise self.unexpected(f"'{text}'")

    def take(self, kind: str) -> Token:
        token = self.peek()
        if token.kind != kind:
            raise self.unexpected(f"a {kind}")
        self.next += 1
        return token

    def unexpected(self, wanted: str) -> CompileError:
        kind, text, line = self.peek()
        found = {"end": "the end of the input", "newline": "the end of the line"}.get(
            kind, f"'{text}'"
        )
        return CompileError(f"expected {wanted} but found {found}", line)

    def emit(self, op: Op, arg: int = 0) -> int:
        """Appends an instruction and returns its index."""
        self.code.append(Instr(op, arg))
        return len(self.code) - 1

    def patch(self, index: int) -> None:
        """Makes the jump at index land on the next instruction to be emitted."""
        self.code[index] = Instr(self.code[index].op, len(self.code))

    def slot(self, name: Token) -> int:
        if name.text not in self.slots:
            raise CompileError(f"undefined variable '{name.text}'", name.line)
        return self.slots[name.text]

    def skip_separators(self) -> None:
        while self.peek().kind == "newline" or self.at(";"):
            self.next += 1

    def statements(self, end: str | None = None) -> None:
        """Statements up to the symbol `end`, or up to the end of the input."""
        self.skip_separators()
        while not (self.at(end) if end else self.peek().kind == "end"):
            self.statement()
            if not (self.peek().kind in ("newline", "end") or self.at(";", "}")):
                raise self.unexpected("the end of the statement")
            self.skip_separators()

    def block(self) -> None:
        self.expect("{")
        self.statements("}")
        self.expect("}")

    def statement(self) -> None:
        match self.accept("let", "print", "while", "if"):
            case "let":
                self.let_statement()
            case "print":
                self.expression()
                self.emit(Op.PRINT)
            case "while":
                self.while_statement()
            case "if":
                self.if_statement()
            case _ if self.peek().kind == "name":
                name = self.take("name")
                self.expect("=")
                self.expression()
                self.emit(Op.STORE, self.slot(name))
            case _:
                raise self.unexpected("a statement")

    # the methods run after the keyword was taken
    def let_statement(self) -> None:
        name = self.take("name")
        if name.text in self.slots:
            raise CompileError(f"'{name.text}' is already declared", name.line)
        self.expect("=")
        self.expression()  # before the declaration: `let x = x` is an error
        self.slots[name.text] = len(self.slots)
        self.emit(Op.STORE, self.slots[name.text])

    def while_statement(self) -> None:
        start = len(self.code)
        self.expression()
        leave = self.emit(Op.JUMP_IF_ZERO)
        self.block()
        self.emit(Op.JUMP, start)
        self.patch(leave)  # the target is the current length of the code

    def if_statement(self) -> None:
        self.expression()
        skip = self.emit(Op.JUMP_IF_ZERO)
        self.block()
        if self.accept("else"):
            leave = self.emit(Op.JUMP)
            self.patch(skip)
            if self.accept("if"):
                self.if_statement()
            else:
                self.block()
            self.patch(leave)
        else:
            self.patch(skip)

    def expression(self) -> None:
        self.sum()
        if comparison := self.accept(*COMPARISONS):
            self.sum()
            self.emit(COMPARISONS[comparison])
            if self.at(*COMPARISONS):
                raise CompileError("comparisons cannot be chained", self.peek().line)

    def sum(self) -> None:
        self.product()
        while operator := self.accept(*SUMS):
            self.product()
            self.emit(SUMS[operator])

    def product(self) -> None:
        self.unary()
        while operator := self.accept(*PRODUCTS):
            self.unary()
            self.emit(PRODUCTS[operator])

    def unary(self) -> None:
        if self.accept("-"):
            self.unary()
            self.emit(Op.NEG)
        else:
            self.atom()

    def atom(self) -> None:
        if self.accept("("):
            self.expression()
            self.expect(")")
        elif self.peek().kind == "number":
            self.emit(Op.PUSH, int(self.take("number").text))
        elif self.peek().kind == "name":
            self.emit(Op.LOAD, self.slot(self.take("name")))
        else:
            raise self.unexpected("a number, a variable or '('")

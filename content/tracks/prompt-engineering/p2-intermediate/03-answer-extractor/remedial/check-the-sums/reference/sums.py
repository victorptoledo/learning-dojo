import re
from dataclasses import dataclass
from fractions import Fraction

DIGITS = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
SIGNED = rf"[-−]?[ \t]*[$€]?[ \t]*{DIGITS}"
OPERATOR = r"[-+*/×÷−x]"
LEFT = rf"\(*[ \t]*{SIGNED}(?:[ \t]*\)*[ \t]*{OPERATOR}[ \t]*\(*[ \t]*{SIGNED})+[ \t]*\)*"
SUM = re.compile(rf"(?<![\w.,])(?=\S)({LEFT})[ \t]*[=≈][ \t]*(?:about[ \t]+)?({SIGNED})")
TOKEN = re.compile(rf"{DIGITS}|[-+*/()]")
SAME = str.maketrans({"×": "*", "x": "*", "÷": "/", "−": "-", "$": None, "€": None})


@dataclass(frozen=True)
class Sum:
    text: str
    claimed: str
    correct: Fraction | None


def _number(text: str) -> Fraction:
    return Fraction(text.translate(SAME).replace(",", "").replace(" ", "").replace("\t", ""))


class _Calculator:
    """The usual rules: brackets, then * and /, then + and -."""

    def __init__(self, text: str) -> None:
        self.tokens = TOKEN.findall(text.translate(SAME))
        self.at = 0

    def peek(self) -> str:
        return self.tokens[self.at] if self.at < len(self.tokens) else ""

    def take(self) -> str:
        token = self.peek()
        self.at += 1
        return token

    def all(self) -> Fraction:
        value = self.plus()
        if self.peek():
            raise ValueError("something is left")
        return value

    def plus(self) -> Fraction:
        value = self.times()
        while self.peek() in ("+", "-"):
            value = value + self.times() if self.take() == "+" else value - self.times()
        return value

    def times(self) -> Fraction:
        value = self.one()
        while self.peek() in ("*", "/"):
            value = value * self.one() if self.take() == "*" else value / self.one()
        return value

    def one(self) -> Fraction:
        token = self.take()
        if token == "-":
            return -self.one()
        if token == "(":
            value = self.plus()
            if self.take() != ")":
                raise ValueError("a bracket is open")
            return value
        return _number(token)


def _calculate(text: str) -> Fraction | None:
    try:
        return _Calculator(text).all()
    except (ValueError, ZeroDivisionError):
        return None


def find_sums(text: str) -> list[Sum]:
    sums = []
    at = 0
    while match := SUM.search(text, at):
        sums.append(Sum(match.group(), re.sub(r"[\s$€]", "", match[2]), _calculate(match[1])))
        # The result can be the beginning of the next calculation.
        at = match.start(2)
    return sums


def is_right(sum: Sum) -> bool:
    if sum.correct is None:
        return False
    places = len(sum.claimed.partition(".")[2])
    return abs(_number(sum.claimed) - sum.correct) <= Fraction(1, 2 * 10**places)


def first_mistake(text: str) -> Sum | None:
    return next((sum for sum in find_sums(text) if not is_right(sum)), None)

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Sum:
    text: str
    claimed: str
    correct: Fraction | None


def find_sums(text: str) -> list[Sum]:
    raise NotImplementedError("todo")


def is_right(sum: Sum) -> bool:
    raise NotImplementedError("todo")


def first_mistake(text: str) -> Sum | None:
    raise NotImplementedError("todo")

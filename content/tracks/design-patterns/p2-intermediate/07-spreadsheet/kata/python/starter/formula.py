"""Formulas. todo: one class per kind of expression (number, reference, operation, SUM)."""

from abc import ABC, abstractmethod
from collections.abc import Callable

Lookup = Callable[[str], float]


class Expr(ABC):
    @abstractmethod
    def eval(self, cells: Lookup) -> float: ...

    @abstractmethod
    def refs(self) -> set[str]: ...


def parse(text: str) -> Expr:
    """todo: numbers, cell references, + - * /, parentheses and SUM(A1:B2), without the '='."""
    raise NotImplementedError

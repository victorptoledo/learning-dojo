"""A business rule that can be named, tested alone and combined with `&`, `|` and `~`."""

from abc import ABC, abstractmethod
from collections.abc import Callable


class Specification[T](ABC):
    @abstractmethod
    def is_satisfied_by(self, candidate: T) -> bool: ...

    def __and__(self, other: "Specification[T]") -> "Specification[T]":
        return spec(lambda candidate: self.is_satisfied_by(candidate) and other.is_satisfied_by(candidate))

    def __or__(self, other: "Specification[T]") -> "Specification[T]":
        return spec(lambda candidate: self.is_satisfied_by(candidate) or other.is_satisfied_by(candidate))

    def __invert__(self) -> "Specification[T]":
        return spec(lambda candidate: not self.is_satisfied_by(candidate))


class _Predicate[T](Specification[T]):
    def __init__(self, predicate: Callable[[T], bool]) -> None:
        self._predicate = predicate

    def is_satisfied_by(self, candidate: T) -> bool:
        return self._predicate(candidate)


def spec[T](predicate: Callable[[T], bool]) -> Specification[T]:
    """A specification from a plain predicate."""
    return _Predicate(predicate)

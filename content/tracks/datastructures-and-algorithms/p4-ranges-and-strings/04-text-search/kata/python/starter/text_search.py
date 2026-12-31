from collections.abc import Iterable


def prefix_function(p: str) -> list[int]:
    """For each prefix of p, the length of its longest proper prefix that is its suffix."""
    raise NotImplementedError("todo prefix function")


def find_all(text: str, pattern: str) -> list[int]:
    """Every start of the pattern in the text, overlapping matches included, in order."""
    raise NotImplementedError("todo find all")


def smallest_period(s: str) -> int:
    """The smallest p such that s is its first p characters repeated; 0 for ""."""
    raise NotImplementedError("todo smallest period")


def count_all(text: str, patterns: Iterable[str]) -> dict[str, int]:
    """How often each pattern occurs in the text; all have the same, positive length."""
    raise NotImplementedError("todo count all")


def longest_repeated(s: str) -> str:
    """The longest substring that occurs at least twice, the earliest one on ties."""
    raise NotImplementedError("todo longest repeated")

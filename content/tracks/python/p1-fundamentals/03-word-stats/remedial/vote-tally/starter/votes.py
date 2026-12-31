"""Counting the votes of a club."""

from collections.abc import Iterable


def clean(votes: Iterable[str]) -> list[str]:
    """The votes in order, stripped and case-folded, without the blank ones."""
    raise NotImplementedError("todo: write clean()")


def ranking(votes: Iterable[str]) -> list[tuple[str, int]]:
    """(name, count) for every name: most votes first, ties alphabetical."""
    raise NotImplementedError("todo: write ranking()")


def by_initial(votes: Iterable[str]) -> dict[str, list[str]]:
    """First letter -> the different names that start with it, sorted; keys sorted too."""
    raise NotImplementedError("todo: write by_initial()")

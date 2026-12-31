"""Counting the votes of a club."""

from collections import Counter, defaultdict
from collections.abc import Iterable


def clean(votes: Iterable[str]) -> list[str]:
    """The votes in order, stripped and case-folded, without the blank ones."""
    return [vote.strip().casefold() for vote in votes if vote.strip()]


def ranking(votes: Iterable[str]) -> list[tuple[str, int]]:
    """(name, count) for every name: most votes first, ties alphabetical."""
    counts = Counter(clean(votes))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def by_initial(votes: Iterable[str]) -> dict[str, list[str]]:
    """First letter -> the different names that start with it, sorted; keys sorted too."""
    groups: defaultdict[str, set[str]] = defaultdict(set)
    for name in clean(votes):
        groups[name[0]].add(name)
    return {initial: sorted(groups[initial]) for initial in sorted(groups)}

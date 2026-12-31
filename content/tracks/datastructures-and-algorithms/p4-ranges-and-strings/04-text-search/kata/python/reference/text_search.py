import random
from collections.abc import Iterable, Iterator

MOD = (1 << 61) - 1
BASE = random.randrange(1 << 20, 1 << 60)  # random: nobody can prepare collisions


def prefix_function(p: str) -> list[int]:
    """For each prefix of p, the length of its longest proper prefix that is its suffix."""
    pi = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = pi[k - 1]
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi


def find_all(text: str, pattern: str) -> list[int]:
    """Every start of the pattern in the text, overlapping matches included, in order."""
    if not pattern:
        raise ValueError("empty pattern")
    pi = prefix_function(pattern)
    starts = []
    k = 0
    for i, c in enumerate(text):
        while k and c != pattern[k]:
            k = pi[k - 1]
        if c == pattern[k]:
            k += 1
        if k == len(pattern):
            starts.append(i - k + 1)
            k = pi[k - 1]
    return starts


def smallest_period(s: str) -> int:
    """The smallest p such that s is its first p characters repeated; 0 for ""."""
    if not s:
        return 0
    period = len(s) - prefix_function(s)[-1]
    return period if len(s) % period == 0 else len(s)


def count_all(text: str, patterns: Iterable[str]) -> dict[str, int]:
    """How often each pattern occurs in the text; all have the same, positive length."""
    counts = dict.fromkeys(patterns, 0)
    if "" in counts:
        raise ValueError("empty pattern")
    lengths = {len(pattern) for pattern in counts}
    if len(lengths) > 1:
        raise ValueError(f"patterns of different lengths: {sorted(lengths)}")
    if not counts:
        return counts
    [length] = lengths
    by_hash: dict[int, list[str]] = {}
    for pattern in counts:
        by_hash.setdefault(next(_window_hashes(pattern, length)), []).append(pattern)
    for start, h in enumerate(_window_hashes(text, length)):
        for pattern in by_hash.get(h, ()):
            if text.startswith(pattern, start):  # hashes can collide
                counts[pattern] += 1
    return counts


def longest_repeated(s: str) -> str:
    """The longest substring that occurs at least twice, the earliest one on ties."""
    best = ""
    low, high = 0, len(s) - 1  # the length of the answer is in [low, high]
    while low < high:
        length = (low + high + 1) // 2
        start = _first_repeated(s, length)
        if start < 0:
            high = length - 1
        else:
            low, best = length, s[start : start + length]
    return best


def _first_repeated(s: str, length: int) -> int:
    """The earliest start of a substring of this length that occurs again, or -1."""
    first: dict[int, int] = {}
    best = -1
    for start, h in enumerate(_window_hashes(s, length)):
        earlier = first.setdefault(h, start)
        # compare the characters only when the repeat would improve the answer
        improves = earlier < start and (best < 0 or earlier < best)
        if improves and s.startswith(s[start : start + length], earlier):
            best = earlier
    return best


def _window_hashes(s: str, length: int) -> Iterator[int]:
    """The hash of s[0:length], s[1:length + 1], and so on: O(1) for each one."""
    if length > len(s):
        return
    codes = [ord(c) for c in s]
    h = 0
    for code in codes[:length]:
        h = (h * BASE + code) % MOD
    yield h
    high = pow(BASE, length - 1, MOD)  # the weight of the character that leaves
    for leaving, entering in zip(codes, codes[length:], strict=False):
        h = ((h - leaving * high) * BASE + entering) % MOD
        yield h

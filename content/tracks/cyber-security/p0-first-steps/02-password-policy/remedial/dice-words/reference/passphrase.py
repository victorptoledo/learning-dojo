"""Passphrases from dice, and how strong they are."""

import math
import secrets
from collections.abc import Callable, Sequence

SECONDS_PER_YEAR = 365 * 24 * 60 * 60


def _different(words: Sequence[str]) -> list[str]:
    different = list(dict.fromkeys(words))
    if len(different) < 2:
        raise ValueError("a list needs two different words")
    return different


def make(
    words: Sequence[str], count: int, pick: Callable[[Sequence[str]], str] = secrets.choice
) -> str:
    different = _different(words)
    if count < 1:
        raise ValueError("a passphrase needs a word")
    return " ".join(pick(different) for _ in range(count))


def bits(words: Sequence[str], count: int) -> float:
    if count < 1:
        raise ValueError("a passphrase needs a word")
    return count * math.log2(len(_different(words)))


def words_for(words: Sequence[str], wanted_bits: float) -> int:
    count = 1
    while bits(words, count) < wanted_bits:
        count += 1
    return count


def years(strength: float, guesses_per_second: float) -> float:
    return 2 ** (strength - 1) / guesses_per_second / SECONDS_PER_YEAR

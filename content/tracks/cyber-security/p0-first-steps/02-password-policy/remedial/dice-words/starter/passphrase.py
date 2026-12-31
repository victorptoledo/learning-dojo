"""Passphrases from dice, and how strong they are."""

import secrets
from collections.abc import Callable, Sequence


def make(
    words: Sequence[str], count: int, pick: Callable[[Sequence[str]], str] = secrets.choice
) -> str:
    raise NotImplementedError("todo make")


def bits(words: Sequence[str], count: int) -> float:
    raise NotImplementedError("todo bits")


def words_for(words: Sequence[str], wanted_bits: float) -> int:
    raise NotImplementedError("todo words_for")


def years(strength: float, guesses_per_second: float) -> float:
    raise NotImplementedError("todo years")

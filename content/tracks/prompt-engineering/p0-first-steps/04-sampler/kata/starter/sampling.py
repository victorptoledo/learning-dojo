"""How a model picks its next token: penalties, temperature, top-k, top-p and sampling."""

import random
from collections.abc import Iterable


def ranked(probs: dict[str, float]) -> list[str]:
    """Tokens from the most to the least likely; equal probabilities in alphabetical order."""
    return sorted(probs, key=lambda token: (-probs[token], token))


def apply_penalties(
    logits: dict[str, float],
    generated: Iterable[str],
    presence: float = 0.0,
    frequency: float = 0.0,
) -> dict[str, float]:
    """Logits lowered by `presence` once for every token already generated, and by
    `frequency` once per time it was generated."""
    raise NotImplementedError("todo: write apply_penalties()")


def softmax(logits: dict[str, float], temperature: float = 1.0) -> dict[str, float]:
    """Probabilities from logits divided by the temperature; ValueError when it is not above 0."""
    raise NotImplementedError("todo: write softmax()")


def greedy(logits: dict[str, float]) -> str:
    """The token with the highest logit; ties go to the alphabetically first token."""
    raise NotImplementedError("todo: write greedy()")


def top_k(probs: dict[str, float], k: int) -> dict[str, float]:
    """The k most likely tokens, renormalised to add up to 1."""
    raise NotImplementedError("todo: write top_k()")


def top_p(probs: dict[str, float], p: float) -> dict[str, float]:
    """The smallest set of most likely tokens whose probabilities reach p, renormalised."""
    raise NotImplementedError("todo: write top_p()")


def sample(probs: dict[str, float], rng: random.Random) -> str:
    """One token drawn with rng.random(), walking the ranked tokens' cumulative probabilities."""
    raise NotImplementedError("todo: write sample()")


def next_token(
    logits: dict[str, float],
    *,
    temperature: float = 1.0,
    k: int | None = None,
    p: float | None = None,
    rng: random.Random | None = None,
) -> str:
    """Greedy at temperature 0, else softmax, then top-k, then top-p, then a draw."""
    raise NotImplementedError("todo: write next_token()")

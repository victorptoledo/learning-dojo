"""How a model picks its next token: penalties, temperature, top-k, top-p and sampling."""

import math
import random
from collections import Counter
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
    counts = Counter(generated)
    return {
        token: logit - (presence if counts[token] else 0.0) - frequency * counts[token]
        for token, logit in logits.items()
    }


def softmax(logits: dict[str, float], temperature: float = 1.0) -> dict[str, float]:
    """Probabilities from logits divided by the temperature; ValueError when it is not above 0."""
    if temperature <= 0:
        raise ValueError("temperature must be above 0; use greedy() for temperature 0")
    if not logits:
        raise ValueError("no tokens")
    scaled = {token: logit / temperature for token, logit in logits.items()}
    top = max(scaled.values())
    weights = {token: math.exp(value - top) for token, value in scaled.items()}
    total = sum(weights.values())
    return {token: weight / total for token, weight in weights.items()}


def greedy(logits: dict[str, float]) -> str:
    """The token with the highest logit; ties go to the alphabetically first token."""
    if not logits:
        raise ValueError("no tokens")
    return ranked(logits)[0]


def renormalize(probs: dict[str, float], keep: list[str]) -> dict[str, float]:
    total = sum(probs[token] for token in keep)
    return {token: probs[token] / total for token in keep}


def top_k(probs: dict[str, float], k: int) -> dict[str, float]:
    """The k most likely tokens, renormalised to add up to 1."""
    if k < 1:
        raise ValueError("k must be at least 1")
    return renormalize(probs, ranked(probs)[:k])


def top_p(probs: dict[str, float], p: float) -> dict[str, float]:
    """The smallest set of most likely tokens whose probabilities reach p, renormalised."""
    if not 0 < p <= 1:
        raise ValueError("p must be above 0 and at most 1")
    keep: list[str] = []
    mass = 0.0
    for token in ranked(probs):
        keep.append(token)
        mass += probs[token]
        if mass >= p - 1e-12:
            break
    return renormalize(probs, keep)


def sample(probs: dict[str, float], rng: random.Random) -> str:
    """One token drawn with rng.random(), walking the ranked tokens' cumulative probabilities."""
    order = ranked(probs)
    draw = rng.random()
    mass = 0.0
    for token in order:
        mass += probs[token]
        if draw < mass:
            return token
    return order[-1]


def next_token(
    logits: dict[str, float],
    *,
    temperature: float = 1.0,
    k: int | None = None,
    p: float | None = None,
    rng: random.Random | None = None,
) -> str:
    """Greedy at temperature 0, else softmax, then top-k, then top-p, then a draw."""
    if temperature == 0:
        return greedy(logits)
    probs = softmax(logits, temperature)
    if k is not None:
        probs = top_k(probs, k)
    if p is not None:
        probs = top_p(probs, p)
    return sample(probs, rng or random.Random())

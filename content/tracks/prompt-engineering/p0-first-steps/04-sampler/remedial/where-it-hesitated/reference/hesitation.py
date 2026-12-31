import math
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Token:
    text: str
    logprob: float
    others: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class Spot:
    start: int
    end: int
    text: str
    margin: float
    instead: str


def probability(tokens: list[Token]) -> float:
    return math.exp(math.fsum(token.logprob for token in tokens))


def perplexity(tokens: list[Token]) -> float:
    if not tokens:
        return 1.0
    return math.exp(-math.fsum(token.logprob for token in tokens) / len(tokens))


def margin(token: Token) -> float:
    if not token.others:
        return 1.0
    return math.exp(token.logprob) - math.exp(max(token.others.values()))


def weak_spots(tokens: list[Token], below: float = 0.2) -> list[Spot]:
    spots: list[Spot] = []
    start = 0
    for token in tokens:
        end = start + len(token.text)
        if token.text.strip() and margin(token) < below:
            spot = Spot(start, end, token.text, margin(token), max(token.others, key=token.others.__getitem__, default=""))
            if spots and spots[-1].end == start:
                before = spots.pop()
                weaker = min(before, spot, key=lambda s: s.margin)
                spot = Spot(before.start, end, before.text + spot.text, weaker.margin, weaker.instead)
            spots.append(spot)
        start = end
    return spots

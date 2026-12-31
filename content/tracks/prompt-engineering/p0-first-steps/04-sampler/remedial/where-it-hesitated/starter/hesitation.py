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
    raise NotImplementedError("todo")


def perplexity(tokens: list[Token]) -> float:
    raise NotImplementedError("todo")


def margin(token: Token) -> float:
    raise NotImplementedError("todo")


def weak_spots(tokens: list[Token], below: float = 0.2) -> list[Spot]:
    raise NotImplementedError("todo")

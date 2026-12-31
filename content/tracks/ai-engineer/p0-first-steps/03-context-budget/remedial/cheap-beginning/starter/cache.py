from dataclasses import dataclass

MINIMUM = 1000


@dataclass(frozen=True)
class Block:
    text: str
    tokens: int
    changes: float = 0.0


def shared_tokens(before: list[Block], now: list[Block]) -> int:
    raise NotImplementedError("todo")


def price(requests: list[list[Block]], per_million: float) -> float:
    raise NotImplementedError("todo")


def best_order(blocks: list[Block]) -> list[Block]:
    raise NotImplementedError("todo")

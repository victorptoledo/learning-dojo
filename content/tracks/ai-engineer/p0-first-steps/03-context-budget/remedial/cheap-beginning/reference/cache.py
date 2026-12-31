from dataclasses import dataclass

MINIMUM = 1000
READ_FACTOR = 0.1
WRITE_FACTOR = 1.25


@dataclass(frozen=True)
class Block:
    text: str
    tokens: int
    changes: float = 0.0


def shared_tokens(before: list[Block], now: list[Block]) -> int:
    shared = 0
    for old, new in zip(before, now):
        if old.text != new.text:
            break
        shared += new.tokens
    return shared if shared >= MINIMUM else 0


def price(requests: list[list[Block]], per_million: float) -> float:
    total = 0.0
    for i, request in enumerate(requests):
        tokens = sum(block.tokens for block in request)
        shared = max((shared_tokens(before, request) for before in requests[:i]), default=0)
        factor = WRITE_FACTOR if tokens >= MINIMUM else 1.0
        total += shared * READ_FACTOR + (tokens - shared) * factor
    return total * per_million / 1_000_000


def best_order(blocks: list[Block]) -> list[Block]:
    return sorted(blocks, key=lambda block: block.changes)

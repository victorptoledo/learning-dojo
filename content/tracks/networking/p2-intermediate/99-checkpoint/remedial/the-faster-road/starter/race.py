from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any


class AllFailed(OSError):
    def __init__(self, failed: dict[str, str]) -> None:
        super().__init__("; ".join(f"{address}: {error}" for address, error in failed.items()) or "no address")
        self.failed = failed


@dataclass
class Won:
    address: str
    connection: Any
    failed: dict[str, str] = field(default_factory=dict)


def order(addresses: list[str]) -> list[str]:
    raise NotImplementedError("todo")


async def connect(
    addresses: list[str], open: Callable[[str], Awaitable[Any]], delay: float = 0.25, limit: float = 10.0
) -> Won:
    raise NotImplementedError("todo")

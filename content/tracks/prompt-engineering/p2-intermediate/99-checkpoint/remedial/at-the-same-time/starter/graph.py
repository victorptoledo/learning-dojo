from collections.abc import Awaitable, Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    name: str
    template: str


def waits_for(step: Step) -> set[str]:
    raise NotImplementedError("todo")


def check(steps: list[Step]) -> list[str]:
    raise NotImplementedError("todo")


async def run(steps: list[Step], text: str, ask: Callable[[str], Awaitable[str]], at_once: int = 5) -> dict[str, str]:
    raise NotImplementedError("todo")

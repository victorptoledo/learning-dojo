import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Answer:
    text: str
    cached: bool
    similarity: float | None = None


class SemanticCache:
    def __init__(
        self,
        embed: Callable[[str], list[float]],
        ask: Callable[[str], str],
        threshold: float = 0.9,
        seconds: float = 3600,
        now: Callable[[], float] = time.monotonic,
    ) -> None:
        raise NotImplementedError("todo")

    def answer(self, question: str, user: str | None = None) -> Answer:
        raise NotImplementedError("todo")

    def forget(self, user: str | None) -> None:
        raise NotImplementedError("todo")

from collections.abc import Callable
from dataclasses import dataclass


class NotShorter(Exception):
    pass


@dataclass(frozen=True)
class Result:
    text: str
    calls: int
    levels: int


def parts(text: str, limit: int) -> list[str]:
    raise NotImplementedError("todo")


def summarize(text: str, model: Callable[[str], str], limit: int) -> Result:
    raise NotImplementedError("todo")

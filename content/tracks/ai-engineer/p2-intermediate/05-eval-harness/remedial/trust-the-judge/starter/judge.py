from collections.abc import Callable
from dataclasses import dataclass

Judge = Callable[[str, str, str], str]


@dataclass(frozen=True)
class Agreement:
    rate: float
    kappa: float
    too_kind: list[int]
    too_strict: list[int]


def agreement(human: list[bool], judge: list[bool]) -> Agreement:
    raise NotImplementedError("todo")


def compare(judge: Judge, question: str, a: str, b: str) -> str:
    raise NotImplementedError("todo")


def position_bias(judge: Judge, pairs: list[tuple[str, str]]) -> float:
    raise NotImplementedError("todo")

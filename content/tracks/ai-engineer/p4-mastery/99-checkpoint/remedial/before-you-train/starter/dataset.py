from dataclasses import dataclass


@dataclass(frozen=True)
class Example:
    line: int
    messages: list[dict[str, str]]


def read(text: str) -> tuple[list[Example], list[str]]:
    raise NotImplementedError("todo")


def duplicates(examples: list[Example]) -> list[tuple[int, int]]:
    raise NotImplementedError("todo")


def leaks(train: list[Example], test: list[Example]) -> list[int]:
    raise NotImplementedError("todo")


def split(examples: list[Example], part: float, seed: int) -> tuple[list[Example], list[Example]]:
    raise NotImplementedError("todo")

from dataclasses import dataclass


@dataclass(frozen=True)
class Example:
    input: str
    output: str


def problems(examples: list[Example]) -> list[str]:
    raise NotImplementedError("todo")


def fair_order(examples: list[Example]) -> list[Example]:
    raise NotImplementedError("todo")

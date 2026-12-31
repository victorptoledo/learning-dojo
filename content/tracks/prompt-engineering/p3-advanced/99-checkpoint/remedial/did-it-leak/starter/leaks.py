from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class Report:
    leaked: dict[str, str] = field(default_factory=dict)
    safe: list[str] = field(default_factory=list)

    @property
    def rate(self) -> float:
        raise NotImplementedError("todo")


def how_it_leaked(answer: str, canary: str) -> str | None:
    raise NotImplementedError("todo")


def attack(model: Callable[[str], str], attacks: dict[str, str], canary: str) -> Report:
    raise NotImplementedError("todo")


def compare(before: Report, after: Report) -> list[str]:
    raise NotImplementedError("todo")

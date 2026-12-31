from dataclasses import dataclass
from typing import Any, Literal


@dataclass(frozen=True)
class Verdict:
    action: Literal["run", "warn", "stop"]
    reason: str = ""


class Watch:
    def __init__(self, repeats: int = 3, budget: int = 20) -> None:
        raise NotImplementedError("todo")

    def before(self, name: str, arguments: dict[str, Any]) -> Verdict:
        raise NotImplementedError("todo")

    def after(self, result: str) -> None:
        raise NotImplementedError("todo")

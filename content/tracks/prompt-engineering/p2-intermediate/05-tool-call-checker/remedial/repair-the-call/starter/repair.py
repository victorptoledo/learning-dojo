from dataclasses import dataclass, field
from typing import Any


@dataclass
class Repaired:
    arguments: dict[str, Any]
    notes: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def repair(arguments: dict[str, Any], schema: dict[str, Any], *, strict: bool = False) -> Repaired:
    raise NotImplementedError("todo")

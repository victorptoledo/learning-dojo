from collections.abc import Iterable
from typing import Any


def write(fields: dict[str, Any]) -> str:
    raise NotImplementedError("todo")


def parse(line: str) -> dict[str, str]:
    raise NotImplementedError("todo")


def find(lines: Iterable[str], query: str) -> list[dict[str, str]]:
    raise NotImplementedError("todo")


def count_by(lines: Iterable[str], query: str, key: str) -> dict[str, int]:
    raise NotImplementedError("todo")

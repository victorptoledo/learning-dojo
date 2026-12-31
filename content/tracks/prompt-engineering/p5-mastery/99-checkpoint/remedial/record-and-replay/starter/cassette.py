from collections.abc import Callable
from pathlib import Path
from typing import Any

Request = dict[str, Any]


class NotRecorded(Exception):
    pass


def request_key(request: Request) -> str:
    raise NotImplementedError("todo")


class Cassette:
    def __init__(self, path: Path, mode: str, ask: Callable[[Request], str] | None = None) -> None:
        raise NotImplementedError("todo")

    def answer(self, request: Request) -> str:
        raise NotImplementedError("todo")

    def save(self, *, prune: bool = False) -> None:
        raise NotImplementedError("todo")

    def unused(self) -> list[str]:
        raise NotImplementedError("todo")

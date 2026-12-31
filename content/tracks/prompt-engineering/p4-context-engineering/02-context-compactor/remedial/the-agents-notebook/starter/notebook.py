from typing import Any


class Notebook:
    def __init__(self, limit: int = 2000) -> None:
        raise NotImplementedError("todo")

    def run(self, command: dict[str, Any]) -> str:
        raise NotImplementedError("todo")

    def for_prompt(self) -> str:
        raise NotImplementedError("todo")

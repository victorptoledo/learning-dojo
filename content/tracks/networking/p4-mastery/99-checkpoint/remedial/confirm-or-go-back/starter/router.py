from collections.abc import Callable

Config = dict[str, str]


class Refused(Exception):
    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


class Router:
    def __init__(self, config: Config, clock: Callable[[], float], check: Callable[[Config], list[str]]) -> None:
        raise NotImplementedError("todo")

    @property
    def running(self) -> Config:
        raise NotImplementedError("todo")

    @property
    def history(self) -> list[tuple[int, str]]:
        raise NotImplementedError("todo")

    def set(self, key: str, value: str) -> None:
        raise NotImplementedError("todo")

    def delete(self, key: str) -> None:
        raise NotImplementedError("todo")

    def diff(self) -> list[str]:
        raise NotImplementedError("todo")

    def commit(self, comment: str = "", minutes: float | None = None) -> int:
        raise NotImplementedError("todo")

    def confirm(self) -> None:
        raise NotImplementedError("todo")

    def rollback(self, back: int = 1) -> None:
        raise NotImplementedError("todo")

from collections.abc import Callable
from dataclasses import dataclass

Config = dict[str, str]


class Refused(Exception):
    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class _Commit:
    config: Config
    comment: str


@dataclass(frozen=True)
class _Waiting:
    end: float
    go_back_to: Config


class Router:
    def __init__(self, config: Config, clock: Callable[[], float], check: Callable[[Config], list[str]]) -> None:
        self._clock = clock
        self._check = check
        self._commits = [_Commit(dict(config), "start")]
        self._candidate = dict(config)
        self._waiting: _Waiting | None = None

    @property
    def _current(self) -> Config:
        return self._commits[-1].config

    def _look_at_the_clock(self) -> None:
        if self._waiting and self._clock() >= self._waiting.end:
            self._commits.append(_Commit(self._waiting.go_back_to, "not confirmed"))
            self._candidate = dict(self._current)
            self._waiting = None

    @property
    def running(self) -> Config:
        self._look_at_the_clock()
        return dict(self._current)

    @property
    def history(self) -> list[tuple[int, str]]:
        self._look_at_the_clock()
        return [(number, commit.comment) for number, commit in enumerate(self._commits)][::-1]

    def set(self, key: str, value: str) -> None:
        self._look_at_the_clock()
        self._candidate[key] = value

    def delete(self, key: str) -> None:
        self._look_at_the_clock()
        del self._candidate[key]

    def diff(self) -> list[str]:
        self._look_at_the_clock()
        old, new = self._current, self._candidate
        lines = []
        for key in sorted(old.keys() | new.keys()):
            if old.get(key) != new.get(key):
                lines += [f"- {key} {old[key]}"] if key in old else []
                lines += [f"+ {key} {new[key]}"] if key in new else []
        return lines

    def commit(self, comment: str = "", minutes: float | None = None) -> int:
        self._look_at_the_clock()
        if self._candidate == self._current:
            raise ValueError("nothing has changed")
        if problems := self._check(dict(self._candidate)):
            raise Refused(problems)
        good = self._waiting.go_back_to if self._waiting else self._current
        self._waiting = None if minutes is None else _Waiting(self._clock() + minutes * 60, good)
        self._commits.append(_Commit(dict(self._candidate), comment))
        return len(self._commits) - 1

    def confirm(self) -> None:
        self._look_at_the_clock()
        if self._waiting is None:
            raise ValueError("nothing to confirm")
        self._waiting = None

    def rollback(self, back: int = 1) -> None:
        self._look_at_the_clock()
        if not 1 <= back < len(self._commits):
            raise ValueError(f"cannot go back {back} commits")
        self._candidate = dict(self._commits[-1 - back].config)

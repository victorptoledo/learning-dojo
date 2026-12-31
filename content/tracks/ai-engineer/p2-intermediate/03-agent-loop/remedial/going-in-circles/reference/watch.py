import json
from dataclasses import dataclass
from typing import Any, Literal

MAX_WARNINGS = 3


@dataclass(frozen=True)
class Verdict:
    action: Literal["run", "warn", "stop"]
    reason: str = ""


@dataclass
class _Repeated:
    result: str
    times: int


class Watch:
    def __init__(self, repeats: int = 3, budget: int = 20) -> None:
        self._repeats = repeats
        self._budget = budget
        self._runs = 0
        self._warnings = 0
        # Each call is its name and its arguments as JSON with sorted keys.
        self._calls: list[tuple[str, str]] = []
        self._results: dict[tuple[str, str], _Repeated] = {}

    def before(self, name: str, arguments: dict[str, Any]) -> Verdict:
        if self._runs >= self._budget:
            return Verdict("stop", f"budget of {self._budget} calls is used up")
        call = (name, json.dumps(arguments, sort_keys=True))
        problem = self._problem(call)
        self._calls.append(call)
        if not problem:
            self._runs += 1
            return Verdict("run")
        self._warnings += 1
        return Verdict("stop", "three warnings") if self._warnings >= MAX_WARNINGS else Verdict("warn", problem)

    def _problem(self, call: tuple[str, str]) -> str:
        name = call[0]
        known = self._results.get(call)
        if known and known.times >= self._repeats - 1:
            return (
                f"you have called {name} {known.times} times with these arguments "
                "and got the same result: try something else"
            )
        a, b, c, d = self._calls[-4:] if len(self._calls) >= 4 else [("", "")] * 4
        if a == c == call and b == d != call:
            first, second = sorted((name, b[0]))
            return f"you are going back and forth between {first} and {second}"
        return ""

    def after(self, result: str) -> None:
        call = self._calls[-1]
        known = self._results.get(call)
        if known and known.result == result:
            known.times += 1
        else:
            self._results[call] = _Repeated(result, 1)

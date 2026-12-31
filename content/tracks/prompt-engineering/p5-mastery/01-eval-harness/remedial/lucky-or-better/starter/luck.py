from dataclasses import dataclass

Results = dict[str, bool]


@dataclass(frozen=True)
class Comparison:
    better: list[str]
    worse: list[str]
    chance: float
    verdict: str


def compare(a: Results, b: Results) -> Comparison:
    raise NotImplementedError("todo")


def needed(better: int, worse: int, limit: float = 0.05) -> int:
    raise NotImplementedError("todo")


def flaky(runs: list[Results]) -> dict[str, float]:
    raise NotImplementedError("todo")

from dataclasses import dataclass, field

Numbers = dict[str, tuple[int, float]]


@dataclass(frozen=True)
class Explained:
    before: float
    after: float
    mix: float
    real: float
    groups: dict[str, float] = field(default_factory=dict)


def explain(before: Numbers, after: Numbers) -> Explained:
    raise NotImplementedError("todo")


def verdict(explained: Explained, limit: float) -> str:
    raise NotImplementedError("todo")

from collections.abc import Callable
from dataclasses import dataclass

Judge = Callable[[str, str, str], str]


@dataclass(frozen=True)
class Agreement:
    rate: float
    kappa: float
    too_kind: list[int]
    too_strict: list[int]


def agreement(human: list[bool], judge: list[bool]) -> Agreement:
    if not human:
        raise ValueError("nothing to compare")
    grades = list(zip(human, judge, strict=True))
    count = len(grades)
    # Whole numbers until the end, so that nothing is lost by rounding.
    same = sum(h == j for h, j in grades) * count
    chance = sum(human) * sum(judge) + (count - sum(human)) * (count - sum(judge))
    return Agreement(
        rate=same / count**2,
        kappa=1.0 if chance == count**2 else (same - chance) / (count**2 - chance),
        too_kind=[i for i, (h, j) in enumerate(grades) if j and not h],
        too_strict=[i for i, (h, j) in enumerate(grades) if h and not j],
    )


def compare(judge: Judge, question: str, a: str, b: str) -> str:
    match judge(question, a, b), judge(question, b, a):
        case "first", "second":
            return "a"
        case "second", "first":
            return "b"
        case _:
            return "tie"


def position_bias(judge: Judge, pairs: list[tuple[str, str]]) -> float:
    if not pairs:
        return 0.0
    verdicts = [judge(question, answer, answer) for question, answer in pairs]
    return (verdicts.count("first") - verdicts.count("second")) / len(pairs)

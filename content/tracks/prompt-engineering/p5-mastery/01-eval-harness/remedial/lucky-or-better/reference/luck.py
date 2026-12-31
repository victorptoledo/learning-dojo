import math
from dataclasses import dataclass
from itertools import count

Results = dict[str, bool]
LIMIT = 0.05


@dataclass(frozen=True)
class Comparison:
    better: list[str]
    worse: list[str]
    chance: float
    verdict: str


def _chance(better: int, worse: int) -> float:
    n = better + worse
    ways = 2 * sum(math.comb(n, i) for i in range(min(better, worse) + 1))
    return min(1.0, ways / 2**n)


def compare(a: Results, b: Results) -> Comparison:
    if a.keys() != b.keys():
        raise ValueError("the two versions had different cases")
    better = sorted(case for case in a if b[case] and not a[case])
    worse = sorted(case for case in a if a[case] and not b[case])
    chance = _chance(len(better), len(worse))
    if chance > LIMIT:
        verdict = "cannot say"
    else:
        verdict = "better" if len(better) > len(worse) else "worse"
    return Comparison(better, worse, chance, verdict)


def needed(better: int, worse: int, limit: float = LIMIT) -> int:
    if better == worse:
        raise ValueError("there is no difference to find")
    return next(m for m in count(1) if _chance(m * better, m * worse) <= limit)


def flaky(runs: list[Results]) -> dict[str, float]:
    if not runs:
        return {}
    parts = {case: sum(run[case] for run in runs) / len(runs) for case in runs[0]}
    unsure = [case for case, part in parts.items() if 0 < part < 1]
    # Rounding, so that 1/3 and 2/3 are equally near to one half.
    return {case: parts[case] for case in sorted(unsure, key=lambda case: (round(abs(parts[case] - 0.5), 9), case))}

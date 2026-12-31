from collections import Counter
from dataclasses import dataclass

Profile = dict[tuple[str, ...], int]


@dataclass(frozen=True)
class Cost:
    own: float
    total: float


def read(text: str) -> Profile:
    profile: Counter[tuple[str, ...]] = Counter()
    for line in text.splitlines():
        if not line.strip():
            continue
        stack, _, samples = line.strip().rpartition(" ")
        if not stack or not (samples.isascii() and samples.isdigit()):
            raise ValueError(f"cannot read {line!r}")
        profile[tuple(stack.split(";"))] += int(samples)
    return dict(profile)


def functions(profile: Profile) -> dict[str, Cost]:
    everything = sum(profile.values())
    if not everything:
        return {}
    own: Counter[str] = Counter()
    total: Counter[str] = Counter()
    for stack, samples in profile.items():
        own[stack[-1]] += samples
        for name in set(stack):
            total[name] += samples
    names = sorted(total, key=lambda name: (-own[name], name))
    return {name: Cost(own[name] / everything, total[name] / everything) for name in names}


def hottest(profile: Profile) -> list[str]:
    path: list[str] = []
    while True:
        level = len(path)
        above: Counter[str] = Counter()
        own = 0
        for stack, samples in profile.items():
            if list(stack[:level]) != path:
                continue
            if len(stack) == level:
                own = samples
            else:
                above[stack[level]] += samples
        widest = min(above, key=lambda name: (-above[name], name), default=None)
        if widest is None or above[widest] <= own:
            return path
        path.append(widest)


def slower(before: Profile, after: Profile, limit: float = 0.02) -> list[tuple[str, float]]:
    old = functions(before)
    changes = [(name, cost.own - (old[name].own if name in old else 0)) for name, cost in functions(after).items()]
    return sorted((change for change in changes if change[1] >= limit), key=lambda change: (-change[1], change[0]))

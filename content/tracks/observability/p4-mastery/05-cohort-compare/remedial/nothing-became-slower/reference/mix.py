from dataclasses import dataclass, field

Numbers = dict[str, tuple[int, float]]


@dataclass(frozen=True)
class Explained:
    before: float
    after: float
    mix: float
    real: float
    groups: dict[str, float] = field(default_factory=dict)


def _average(numbers: Numbers) -> tuple[float, int]:
    count = sum(count for count, _ in numbers.values())
    if count == 0:
        raise ValueError("there are no requests")
    return sum(count * mean for count, mean in numbers.values()) / count, count


def explain(before: Numbers, after: Numbers) -> Explained:
    old, _ = _average(before)
    new, count = _average(after)
    pieces = {
        group: own / count * (mean - before[group][1])
        for group, (own, mean) in after.items()
        if own and group in before and before[group][0] and mean != before[group][1]
    }
    real = sum(pieces.values())
    ordered = dict(sorted(pieces.items(), key=lambda item: (-abs(item[1]), item[0])))
    return Explained(old, new, new - old - real, real, ordered)


def verdict(explained: Explained, limit: float) -> str:
    large_change = abs(explained.after - explained.before) >= limit
    if large_change and abs(explained.real) < abs(explained.mix):
        return f"other requests ({explained.mix:+.1f})"
    if large_change:
        word = "slower" if explained.real > 0 else "faster"
    elif abs(explained.real) >= limit:
        word = "hidden"
    else:
        return "nothing"
    group, piece = next(iter(explained.groups.items()))
    return f"{word}: {group} ({piece:+.1f})"

from collections import defaultdict
from collections.abc import Collection
from dataclasses import dataclass

Series = dict[str, str]
NAME = "__name__"


@dataclass(frozen=True)
class Label:
    name: str
    values: int
    left: int


@dataclass(frozen=True)
class Saving:
    metric: str
    remove: tuple[str, ...]
    saved: int


def _count(series: list[Series], without: Collection[str] = ()) -> int:
    return len({frozenset((name, value) for name, value in one.items() if name not in without) for one in series})


def _groups(series: list[Series]) -> dict[str, list[Series]]:
    groups: defaultdict[str, list[Series]] = defaultdict(list)
    for one in series:
        groups[one[NAME]].append(one)
    return groups


def _label_names(series: list[Series]) -> list[str]:
    return sorted({name for one in series for name in one} - {NAME})


def by_metric(series: list[Series]) -> list[tuple[str, int]]:
    counts = [(metric, _count(own)) for metric, own in _groups(series).items()]
    return sorted(counts, key=lambda item: (-item[1], item[0]))


def labels(series: list[Series], metric: str) -> list[Label]:
    own = [one for one in series if one[NAME] == metric]
    found = [
        Label(name, len({one[name] for one in own if name in one}), _count(own, {name})) for name in _label_names(own)
    ]
    return sorted(found, key=lambda label: (label.left, label.name))


def plan(series: list[Series], used: dict[str, set[str]]) -> list[Saving]:
    savings = []
    for metric, own in _groups(series).items():
        if metric in used:
            remove = tuple(name for name in _label_names(own) if name not in used[metric])
            savings.append(Saving(metric, remove, _count(own) - _count(own, remove)))
        else:
            savings.append(Saving(metric, (), _count(own)))
    return sorted((s for s in savings if s.saved), key=lambda saving: (-saving.saved, saving.metric))


def bill(series: list[Series], used: dict[str, set[str]], price: float) -> tuple[float, float]:
    now = _count(series)
    after = now - sum(saving.saved for saving in plan(series, used))
    return now * price / 1000, after * price / 1000

from collections import Counter, deque
from dataclasses import dataclass
from itertools import takewhile

LONG_RUN = 3
ENOUGH = 4


@dataclass(frozen=True)
class Example:
    input: str
    output: str


def _same_input(examples: list[Example]) -> list[str]:
    groups: dict[str, list[Example]] = {}
    for example in examples:
        groups.setdefault(" ".join(example.input.casefold().split()), []).append(example)
    result = []
    for group in groups.values():
        labels = sorted({example.output for example in group})
        if len(labels) > 1:
            result.append(f"{group[0].input!r} is both {' and '.join(labels)}")
    return result


def problems(examples: list[Example]) -> list[str]:
    result = _same_input(examples)
    counts = Counter(example.output for example in examples)
    if len(counts) < 2:
        return result
    label, count = counts.most_common(1)[0]
    if len(examples) >= ENOUGH and count * 2 > len(examples):
        result.append(f"{label} has {count} of {len(examples)} examples")
    last = examples[-1].output
    run = len(list(takewhile(lambda example: example.output == last, reversed(examples))))
    if run >= LONG_RUN:
        result.append(f"the last {run} examples are {last}")
    return result


def fair_order(examples: list[Example]) -> list[Example]:
    left: dict[str, deque[Example]] = {}
    for example in examples:
        left.setdefault(example.output, deque()).append(example)
    used_at = dict.fromkeys(left, -1)
    ordered: list[Example] = []
    while len(ordered) < len(examples):
        possible = [label for label in left if left[label]]
        others = [label for label in possible if not ordered or label != ordered[-1].output]
        # min returns the first of equal ones, and the dictionary has the order of the list.
        label = min(others or possible, key=lambda label: (-len(left[label]), used_at[label]))
        used_at[label] = len(ordered)
        ordered.append(left[label].popleft())
    return ordered

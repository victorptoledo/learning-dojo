from collections.abc import Callable
from itertools import cycle

Results = dict[tuple[int, float], bool]


def build(filler: list[str], needle: str, words: int, depth: float) -> str:
    left = words - len(needle.split())
    if left < 0:
        raise ValueError(f"the needle does not fit into {words} words")
    place = round(left * depth)
    before: list[str] = []
    after: list[str] = []
    position = 0
    for sentence in cycle(filler):
        if position == left:
            break
        part = sentence.split()[: left - position]
        position += len(part)
        (before if position <= place else after).extend(part)
    return " ".join([*before, *needle.split(), *after])


def run(
    model: Callable[[str], str],
    filler: list[str],
    needle: str,
    question: str,
    answer: str,
    sizes: list[int],
    depths: list[float],
) -> Results:
    results: Results = {}
    for size in sizes:
        for depth in depths:
            prompt = f"{build(filler, needle, size, depth)}\n\n{question}"
            try:
                reply = model(prompt)
            except Exception:
                reply = ""
            results[size, depth] = answer.casefold() in reply.casefold()
    return results


def table(results: Results) -> str:
    sizes = sorted({size for size, _ in results})
    depths = sorted({depth for _, depth in results})
    names = {True: "ok", False: "-", None: "?"}
    rows = [["words", *(f"{depth:.0%}" for depth in depths)]]
    rows += [[str(size), *(names[results.get((size, depth))] for depth in depths)] for size in sizes]
    widths = [max(map(len, column)) for column in zip(*rows, strict=True)]
    return "\n".join("  ".join(cell.rjust(width) for cell, width in zip(row, widths, strict=True)) for row in rows)


def weak_depths(results: Results) -> list[float]:
    found: dict[float, list[bool]] = {}
    for (_, depth), ok in results.items():
        found.setdefault(depth, []).append(ok)
    return sorted(depth for depth, oks in found.items() if sum(oks) * 2 < len(oks))

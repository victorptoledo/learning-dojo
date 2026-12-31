from collections.abc import Callable

Results = dict[tuple[int, float], bool]


def build(filler: list[str], needle: str, words: int, depth: float) -> str:
    raise NotImplementedError("todo")


def run(
    model: Callable[[str], str],
    filler: list[str],
    needle: str,
    question: str,
    answer: str,
    sizes: list[int],
    depths: list[float],
) -> Results:
    raise NotImplementedError("todo")


def table(results: Results) -> str:
    raise NotImplementedError("todo")


def weak_depths(results: Results) -> list[float]:
    raise NotImplementedError("todo")

TILE = 28
MAX_EDGE = 1568
MAX_TOKENS = 1568


def tokens(width: int, height: int) -> int:
    raise NotImplementedError("todo")


def fit(width: int, height: int) -> tuple[int, int]:
    raise NotImplementedError("todo")


def strips(width: int, height: int, overlap: int = 56) -> list[tuple[int, int, int, int]]:
    raise NotImplementedError("todo")


def price(sizes: list[tuple[int, int]], dollars_per_million: float) -> float:
    raise NotImplementedError("todo")

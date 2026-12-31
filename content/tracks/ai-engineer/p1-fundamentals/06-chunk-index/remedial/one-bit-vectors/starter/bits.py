def to_bits(vector: list[float]) -> int:
    raise NotImplementedError("todo")


def distance(a: int, b: int) -> int:
    raise NotImplementedError("todo")


def cosine(a: list[float], b: list[float]) -> float:
    raise NotImplementedError("todo")


class BitIndex:
    def __init__(self, dimensions: int) -> None:
        raise NotImplementedError("todo")

    def add(self, key: str, vector: list[float]) -> None:
        raise NotImplementedError("todo")

    def search(self, query: list[float], k: int, more: int = 4) -> list[tuple[str, float]]:
        raise NotImplementedError("todo")


def recall(found: list[str], truth: list[str]) -> float:
    raise NotImplementedError("todo")

Pair = tuple[str, str]


def learn(text: str, merges: int) -> list[Pair]:
    raise NotImplementedError("todo")


def cut(word: str, pairs: list[Pair]) -> list[str]:
    raise NotImplementedError("todo")


def count(text: str, pairs: list[Pair]) -> int:
    raise NotImplementedError("todo")

from collections import Counter
from itertools import pairwise

Pair = tuple[str, str]


def _join(pieces: list[str], pair: Pair) -> list[str]:
    result: list[str] = []
    i = 0
    while i < len(pieces):
        if tuple(pieces[i : i + 2]) == pair:
            result.append(pieces[i] + pieces[i + 1])
            i += 2
        else:
            result.append(pieces[i])
            i += 1
    return result


def learn(text: str, merges: int) -> list[Pair]:
    words = [list(word) for word in text.split()]
    pairs: list[Pair] = []
    while len(pairs) < merges:
        counts = Counter(pair for word in words for pair in pairwise(word))
        if not counts:
            break
        best = min(counts, key=lambda pair: (-counts[pair], pair))
        if counts[best] < 2:
            break
        pairs.append(best)
        words = [_join(word, best) for word in words]
    return pairs


def cut(word: str, pairs: list[Pair]) -> list[str]:
    pieces = list(word)
    for pair in pairs:
        pieces = _join(pieces, pair)
    return pieces


def count(text: str, pairs: list[Pair]) -> int:
    return sum(len(cut(word, pairs)) for word in text.split())

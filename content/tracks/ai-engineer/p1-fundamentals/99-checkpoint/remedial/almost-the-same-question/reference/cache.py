import math
import re
import time
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Answer:
    text: str
    cached: bool
    similarity: float | None = None


@dataclass(frozen=True)
class _Entry:
    vector: list[float]
    numbers: list[str]
    text: str
    stored: float


def _numbers(text: str) -> list[str]:
    return sorted(re.findall(r"[0-9]+", text))


class SemanticCache:
    def __init__(
        self,
        embed: Callable[[str], list[float]],
        ask: Callable[[str], str],
        threshold: float = 0.9,
        seconds: float = 3600,
        now: Callable[[], float] = time.monotonic,
    ) -> None:
        self._embed = embed
        self._ask = ask
        self._threshold = threshold
        self._seconds = seconds
        self._now = now
        # The oldest entry of each user is first.
        self._entries: defaultdict[str | None, list[_Entry]] = defaultdict(list)
        self.hits = 0
        self.misses = 0

    def answer(self, question: str, user: str | None = None) -> Answer:
        now = self._now()
        entries = [entry for entry in self._entries[user] if now - entry.stored < self._seconds]
        self._entries[user] = entries
        vector, numbers = self._embed(question), _numbers(question)
        scored = [
            (math.sumprod(vector, entry.vector), i, entry.text)
            for i, entry in enumerate(entries)
            if entry.numbers == numbers
        ]
        if scored:
            similarity, _, text = max(scored)
            if similarity >= self._threshold:
                self.hits += 1
                return Answer(text, True, similarity)
        self.misses += 1
        text = self._ask(question)
        entries.append(_Entry(vector, numbers, text, now))
        return Answer(text, False)

    def forget(self, user: str | None) -> None:
        self._entries.pop(user, None)

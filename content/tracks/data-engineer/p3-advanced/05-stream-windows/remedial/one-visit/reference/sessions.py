import math
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Session:
    key: str
    start: int
    end: int
    clicks: int


class Sessions:
    def __init__(self, gap: int, lateness: int) -> None:
        self._gap = gap
        self._lateness = lateness
        self._watermark: float = -math.inf
        self._open: defaultdict[str, list[Session]] = defaultdict(list)

    def add(self, key: str, time: int) -> str:
        if time < self._watermark:
            return "late"
        self._watermark = max(self._watermark, time - self._lateness)
        sessions = self._open[key]
        # There are at most two: two sessions are always at least one gap apart.
        near = [s for s in sessions if s.start - self._gap < time < s.end + self._gap]
        merged = Session(
            key,
            min([time, *(s.start for s in near)]),
            max([time, *(s.end for s in near)]),
            1 + sum(s.clicks for s in near),
        )
        self._open[key] = sorted([*(s for s in sessions if s not in near), merged], key=lambda s: s.start)
        return ("new", "extended", "joined")[len(near)]

    def closed(self) -> list[Session]:
        finished = []
        for key, sessions in list(self._open.items()):
            done = [s for s in sessions if s.end + self._gap <= self._watermark]
            finished += done
            self._open[key] = [s for s in sessions if s not in done]
            if not self._open[key]:
                del self._open[key]
        return sorted(finished, key=lambda s: (s.end, s.key))

    def open_sessions(self, key: str) -> list[Session]:
        return list(self._open.get(key, []))

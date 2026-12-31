from dataclasses import dataclass

MAX_BLOCKS = 3


@dataclass(frozen=True)
class Ack:
    ack: int
    window: int
    blocks: tuple[tuple[int, int], ...] = ()


class Receiver:
    def __init__(self, size: int) -> None:
        self._size = size
        self._next = 0
        self._ready = bytearray()
        # Pieces behind a gap, by their first byte. They never overlap and never touch.
        self._waiting: dict[int, bytes] = {}

    @property
    def ready(self) -> int:
        return len(self._ready)

    @property
    def _window(self) -> int:
        return self._size - len(self._ready)

    def segment(self, seq: int, data: bytes) -> Ack:
        start = max(seq, self._next)
        end = min(seq + len(data), self._next + self._window)
        changed = None
        if start < end:
            changed = self._keep(start, data[start - seq : end - seq])
            if self._next in self._waiting:
                piece = self._waiting.pop(self._next)
                self._ready += piece
                self._next += len(piece)
        blocks = sorted((first, first + len(piece)) for first, piece in self._waiting.items())
        # False comes before True, and the sort keeps the order of the others.
        blocks.sort(key=lambda block: block[0] != changed)
        return Ack(self._next, self._window, tuple(blocks[:MAX_BLOCKS]))

    def _keep(self, start: int, data: bytes) -> int:
        """Joins the new piece with all pieces that it touches. Returns the start of the result."""
        end = start + len(data)
        near = {first: piece for first, piece in self._waiting.items() if first <= end and first + len(piece) >= start}
        first_byte = min([start, *near])
        last_byte = max([end, *(first + len(piece) for first, piece in near.items())])
        joined = bytearray(last_byte - first_byte)
        joined[start - first_byte : end - first_byte] = data
        for first, piece in near.items():
            joined[first - first_byte : first - first_byte + len(piece)] = piece
            del self._waiting[first]
        self._waiting[first_byte] = bytes(joined)
        return first_byte

    def read(self, n: int) -> bytes:
        data = bytes(self._ready[:n])
        del self._ready[:n]
        return data

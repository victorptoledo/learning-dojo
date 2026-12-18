import re
from collections.abc import Iterator

_SHAPE = re.compile(r"([A-Z])([1-9][0-9]?):([A-Z])([1-9][0-9]?)")


class Range:
    """A rectangle of cells such as A1:C2, walked row by row without building a list (Iterator)."""

    def __init__(
        self, first_column: str, first_row: int, last_column: str, last_row: int
    ) -> None:
        self._first_column = first_column
        self._first_row = first_row
        self._last_column = last_column
        self._last_row = last_row

    @classmethod
    def parse(cls, text: str) -> "Range":
        match = _SHAPE.fullmatch(text)
        if not match:
            raise ValueError(f"not a range: {text}")
        c1, r1, c2, r2 = match[1], int(match[2]), match[3], int(match[4])
        if c1 > c2 or r1 > r2:
            raise ValueError(
                f"a range goes from its top-left to its bottom-right cell: {text}"
            )
        return cls(c1, r1, c2, r2)

    def __iter__(self) -> Iterator[str]:
        for row in range(self._first_row, self._last_row + 1):
            for column in range(ord(self._first_column), ord(self._last_column) + 1):
                yield f"{chr(column)}{row}"

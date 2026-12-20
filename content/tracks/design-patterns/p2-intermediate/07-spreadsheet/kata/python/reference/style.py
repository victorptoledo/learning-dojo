from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Style:
    """Intrinsic, immutable state shared by every cell that looks the same (Flyweight)."""

    bold: bool
    color: str


class Styles:
    """The flyweight factory: one Style instance per distinct look."""

    def __init__(self) -> None:
        plain = Style(False, "black")
        self._pool: dict[Style, Style] = {plain: plain}
        self._plain = plain

    def plain(self) -> Style:
        return self._plain

    def of(self, bold: bool, color: str) -> Style:
        key = Style(bold, color)
        return self._pool.setdefault(key, key)

    def count(self) -> int:
        return len(self._pool)

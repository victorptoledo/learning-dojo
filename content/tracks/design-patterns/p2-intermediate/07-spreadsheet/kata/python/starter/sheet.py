from style import Style


class Snapshot:
    """todo: what a Sheet needs to come back to this moment, readable only by the Sheet."""


class Sheet:
    def set(self, name: str, text: str) -> list[str]:
        """Sets a cell to a number, a formula starting with '=', or "" to clear it, and returns the cells whose value changed."""
        raise NotImplementedError

    def value(self, name: str) -> float:
        raise NotImplementedError

    def input(self, name: str) -> str:
        raise NotImplementedError

    def save(self) -> Snapshot:
        raise NotImplementedError

    def restore(self, snapshot: Snapshot) -> None:
        raise NotImplementedError

    def style(self, name: str, bold: bool, color: str) -> None:
        raise NotImplementedError

    def style_of(self, name: str) -> Style:
        raise NotImplementedError

    def distinct_styles(self) -> int:
        raise NotImplementedError

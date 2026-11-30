class Document:
    """The receiver: the text the commands work on. It knows nothing about undo."""

    def __init__(self) -> None:
        self._text = ""

    def insert(self, at: int, fragment: str) -> None:
        if at < 0 or at > len(self._text):
            raise IndexError(f"position {at}")
        self._text = self._text[:at] + fragment + self._text[at:]

    def delete(self, at: int, length: int) -> str:
        """Removes `length` characters at `at` and returns them."""
        if at < 0 or length < 0 or at + length > len(self._text):
            raise IndexError(f"range {at}+{length}")
        removed = self._text[at:at + length]
        self._text = self._text[:at] + self._text[at + length:]
        return removed

    def text(self) -> str:
        return self._text

    def replace_with(self, new_text: str) -> None:
        self._text = new_text

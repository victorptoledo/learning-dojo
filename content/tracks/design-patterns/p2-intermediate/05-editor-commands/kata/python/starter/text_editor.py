from errors import EditorError


class TextEditor:
    """A tiny text editor with undo. Every edit copies the whole text first so that undo can put
    it back, the history is a list of strings kept in step by hand, and there is no redo. A new
    kind of edit means another method that remembers to do all three."""

    def __init__(self) -> None:
        self._text = ""
        self._snapshots: list[str] = []
        self._history: list[str] = []

    def insert(self, at: int, fragment: str) -> None:
        if at < 0 or at > len(self._text):
            raise IndexError(f"position {at}")
        self._snapshots.append(self._text)
        self._text = self._text[:at] + fragment + self._text[at:]
        self._history.append(f"insert {len(fragment)}")

    def delete(self, at: int, length: int) -> None:
        if at < 0 or length < 0 or at + length > len(self._text):
            raise IndexError(f"range {at}+{length}")
        self._snapshots.append(self._text)
        self._text = self._text[:at] + self._text[at + length:]
        self._history.append(f"delete {length}")

    def replace_all(self, target: str, replacement: str) -> None:
        self._snapshots.append(self._text)
        self._text = self._text.replace(target, replacement)
        self._history.append(f"replace {target}->{replacement}")

    def undo(self) -> None:
        if not self._snapshots:
            raise EditorError("nothing to undo")
        self._text = self._snapshots.pop()
        self._history.pop()

    def text(self) -> str:
        return self._text

    def history(self) -> list[str]:
        return list(self._history)

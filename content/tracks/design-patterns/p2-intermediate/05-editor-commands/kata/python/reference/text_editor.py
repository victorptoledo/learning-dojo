from commands import Delete, Insert, ReplaceAll
from editor import Editor


class TextEditor:
    """The old API, kept for its callers: each method builds a command and hands it to the
    editor."""

    def __init__(self) -> None:
        self._editor = Editor()

    def insert(self, at: int, fragment: str) -> None:
        self._editor.run(Insert(at, fragment))

    def delete(self, at: int, length: int) -> None:
        self._editor.run(Delete(at, length))

    def replace_all(self, target: str, replacement: str) -> None:
        self._editor.run(ReplaceAll(target, replacement))

    def undo(self) -> None:
        self._editor.undo()

    def redo(self) -> None:
        self._editor.redo()

    def text(self) -> str:
        return self._editor.text()

    def history(self) -> list[str]:
        return self._editor.history()

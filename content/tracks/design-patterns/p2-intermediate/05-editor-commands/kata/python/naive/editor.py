from command import Command
from document import Document
from errors import EditorError


class Editor:
    """Naive: edits are commands now, but the editor still photographs the whole text before
    each one and undoes by putting the photo back. The structure tests must catch it."""

    def __init__(self) -> None:
        self._document = Document()
        self._done: list[Command] = []
        self._snapshots: list[str] = []
        self._undone: list[Command] = []

    def run(self, command: Command) -> None:
        before = self._document.text()
        command.execute(self._document)
        self._snapshots.append(before)
        self._done.append(command)
        self._undone.clear()

    def undo(self) -> None:
        if not self._done:
            raise EditorError("nothing to undo")
        self._document.replace_with(self._snapshots.pop())
        self._undone.append(self._done.pop())

    def redo(self) -> None:
        if not self._undone:
            raise EditorError("nothing to redo")
        command = self._undone.pop()
        before = self._document.text()
        command.execute(self._document)
        self._snapshots.append(before)
        self._done.append(command)

    def text(self) -> str:
        return self._document.text()

    def history(self) -> list[str]:
        return [command.describe() for command in self._done]

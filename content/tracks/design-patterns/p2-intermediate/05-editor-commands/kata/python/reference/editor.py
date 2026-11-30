from command import Command
from document import Document
from errors import EditorError


class Editor:
    """The invoker: runs commands and keeps the undo and redo stacks. It never copies the
    text."""

    def __init__(self) -> None:
        self._document = Document()
        self._done: list[Command] = []
        self._undone: list[Command] = []

    def run(self, command: Command) -> None:
        command.execute(self._document)
        self._done.append(command)
        self._undone.clear()

    def undo(self) -> None:
        if not self._done:
            raise EditorError("nothing to undo")
        command = self._done.pop()
        command.undo(self._document)
        self._undone.append(command)

    def redo(self) -> None:
        if not self._undone:
            raise EditorError("nothing to redo")
        command = self._undone.pop()
        command.execute(self._document)
        self._done.append(command)

    def text(self) -> str:
        return self._document.text()

    def history(self) -> list[str]:
        """Descriptions of the commands in effect, oldest first."""
        return [command.describe() for command in self._done]

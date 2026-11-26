from typing import Protocol, runtime_checkable

from document import Document


@runtime_checkable
class Command(Protocol):
    """An edit as an object: it can be run, undone after running, and described. A command that
    raises from `execute` must leave the document unchanged."""

    def execute(self, document: Document) -> None: ...

    def undo(self, document: Document) -> None: ...

    def describe(self) -> str: ...

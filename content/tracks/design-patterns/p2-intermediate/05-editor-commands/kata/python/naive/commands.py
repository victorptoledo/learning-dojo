from collections.abc import Sequence
from dataclasses import dataclass

from command import Command
from document import Document


@dataclass(frozen=True)
class Insert:
    at: int
    fragment: str

    def execute(self, document: Document) -> None:
        document.insert(self.at, self.fragment)

    def undo(self, document: Document) -> None:
        document.delete(self.at, len(self.fragment))

    def describe(self) -> str:
        return f"insert {len(self.fragment)}"


class Delete:
    """Remembers what it removed, so undo can put exactly that back."""

    def __init__(self, at: int, length: int) -> None:
        self.at = at
        self.length = length
        self.removed = ""

    def execute(self, document: Document) -> None:
        self.removed = document.delete(self.at, self.length)

    def undo(self, document: Document) -> None:
        document.insert(self.at, self.removed)

    def describe(self) -> str:
        return f"delete {self.length}"


class ReplaceAll:
    """Remembers the text before the replacement: replacing is not reversible in general."""

    def __init__(self, target: str, replacement: str) -> None:
        self.target = target
        self.replacement = replacement
        self.before = ""

    def execute(self, document: Document) -> None:
        self.before = document.text()
        document.replace_with(self.before.replace(self.target, self.replacement))

    def undo(self, document: Document) -> None:
        document.replace_with(self.before)

    def describe(self) -> str:
        return f"replace {self.target}->{self.replacement}"


class Macro:
    """Composite: several commands that run, and undo, as one."""

    def __init__(self, name: str, steps: Sequence[Command]) -> None:
        self.name = name
        self.steps = tuple(steps)

    def execute(self, document: Document) -> None:
        done: list[Command] = []
        try:
            for step in self.steps:
                step.execute(document)
                done.append(step)
        except Exception:
            for step in reversed(done):
                step.undo(document)
            raise

    def undo(self, document: Document) -> None:
        for step in reversed(self.steps):
            step.undo(document)

    def describe(self) -> str:
        return self.name

import ast
from collections.abc import Iterable
from pathlib import Path

import pytest
from command import Command
from commands import Delete, Insert, Macro, ReplaceAll
from document import Document
from editor import Editor
from errors import EditorError
from text_editor import TextEditor


class Shout:
    """A command the grader invents: your Editor must run it without knowing it."""

    def __init__(self) -> None:
        self.before = ""

    def execute(self, document: Document) -> None:
        self.before = document.text()
        document.replace_with(self.before.upper())

    def undo(self, document: Document) -> None:
        document.replace_with(self.before)

    def describe(self) -> str:
        return "shout"


def test_the_old_api_still_works_and_gains_redo():
    editor = TextEditor()
    editor.insert(0, "one two")
    editor.replace_all("o", "*")
    editor.undo()
    assert editor.text() == "one two"
    editor.redo()
    assert editor.text() == "*ne tw*"
    assert editor.history() == ["insert 7", "replace o->*"]
    with pytest.raises(EditorError):
        editor.redo()


def test_undo_and_redo_walk_the_history_both_ways():
    editor = Editor()
    editor.run(Insert(0, "abcdef"))
    editor.run(Delete(1, 2))
    editor.run(Insert(0, ">"))
    assert editor.text() == ">adef"
    editor.undo()
    editor.undo()
    assert editor.text() == "abcdef"
    assert editor.history() == ["insert 6"]
    editor.redo()
    assert editor.text() == "adef"
    editor.redo()
    assert editor.text() == ">adef"
    with pytest.raises(EditorError, match="^nothing to redo$"):
        editor.redo()


def test_a_new_command_clears_the_redo_stack():
    editor = Editor()
    editor.run(Insert(0, "abc"))
    editor.undo()
    editor.run(Insert(0, "xyz"))
    with pytest.raises(EditorError):
        editor.redo()
    assert editor.text() == "xyz"
    editor.undo()
    assert editor.text() == ""
    with pytest.raises(EditorError, match="^nothing to undo$"):
        editor.undo()


def test_delete_puts_back_exactly_what_it_removed():
    editor = Editor()
    editor.run(Insert(0, "keep THIS keep"))
    editor.run(Delete(5, 5))
    assert editor.text() == "keep keep"
    editor.undo()
    assert editor.text() == "keep THIS keep"


def test_a_command_that_fails_is_not_recorded():
    editor = Editor()
    editor.run(Insert(0, "abc"))
    with pytest.raises(IndexError):
        editor.run(Delete(1, 9))
    with pytest.raises(IndexError):
        editor.run(Insert(-1, "x"))
    assert editor.text() == "abc"
    assert editor.history() == ["insert 3"]


def test_the_editor_runs_commands_it_has_never_heard_of():
    editor = Editor()
    editor.run(Insert(0, "quiet"))
    editor.run(Shout())
    assert editor.text() == "QUIET"
    assert editor.history() == ["insert 5", "shout"]
    editor.undo()
    assert editor.text() == "quiet"


def test_a_macro_runs_and_undoes_as_one_step():
    editor = Editor()
    editor.run(Insert(0, "draft"))
    editor.run(Macro("headline", [Insert(0, "# "), Shout(), Insert(7, "!")]))
    assert editor.text() == "# DRAFT!"
    assert editor.history() == ["insert 5", "headline"]
    editor.undo()
    assert editor.text() == "draft"
    editor.redo()
    assert editor.text() == "# DRAFT!"


def test_a_macro_that_fails_halfway_leaves_no_trace():
    editor = Editor()
    editor.run(Insert(0, "abc"))
    broken = Macro("broken", [Insert(0, "x"), Shout(), Delete(10, 1)])
    with pytest.raises(IndexError):
        editor.run(broken)
    assert editor.text() == "abc"
    assert editor.history() == ["insert 3"]


def holds_text(value: object) -> bool:
    if isinstance(value, str):
        return True
    if isinstance(value, Iterable) and not isinstance(value, Document):
        return any(isinstance(item, str) for item in value)
    return False


def test_structure_commands_undo_themselves_and_the_editor_keeps_no_copies_of_the_text():
    for command in (Insert(0, "a"), Delete(0, 1), ReplaceAll("a", "b"), Macro("m", [])):
        assert isinstance(command, Command), f"{type(command).__name__} should satisfy Command"
    editor = Editor()
    editor.run(Insert(0, "some text"))
    editor.run(Delete(0, 5))
    editor.undo()
    for name, value in vars(editor).items():
        assert not holds_text(value), f"Editor must not keep text snapshots; found {name}"
    tree = ast.parse(Path("editor.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        assert not isinstance(node, ast.Match), "Editor should only run, undo and redo commands; found match"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("isinstance", "str"), (
                f"Editor should only run, undo and redo commands; found {node.func.id}"
            )
    assert "snapshot" not in Path("text_editor.py").read_text(encoding="utf-8"), "TextEditor should delegate to Editor"

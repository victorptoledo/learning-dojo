"""Characterisation tests: they pin today's behaviour of TextEditor, so they pass before and
after the refactoring. Keep them green while you move the code."""

import pytest
from errors import EditorError
from text_editor import TextEditor


def test_edits_change_the_text_and_the_history():
    editor = TextEditor()
    editor.insert(0, "hello world")
    editor.delete(5, 6)
    editor.insert(5, ", dojo")
    editor.replace_all("o", "0")
    assert editor.text() == "hell0, d0j0"
    assert editor.history() == ["insert 11", "delete 6", "insert 6", "replace o->0"]


def test_undo_goes_back_one_edit_at_a_time():
    editor = TextEditor()
    editor.insert(0, "abc")
    editor.delete(0, 1)
    editor.undo()
    assert editor.text() == "abc"
    editor.undo()
    assert editor.text() == ""
    with pytest.raises(EditorError):
        editor.undo()


def test_edits_out_of_range_are_refused_and_not_recorded():
    editor = TextEditor()
    editor.insert(0, "abc")
    with pytest.raises(IndexError):
        editor.insert(4, "x")
    with pytest.raises(IndexError):
        editor.delete(2, 5)
    assert editor.history() == ["insert 3"]

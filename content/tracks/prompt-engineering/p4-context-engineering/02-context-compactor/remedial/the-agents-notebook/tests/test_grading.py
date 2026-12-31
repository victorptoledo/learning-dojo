import pytest
from notebook import Notebook


@pytest.fixture
def notebook():
    notebook = Notebook(limit=30)
    write(notebook, "b", "one two one")
    write(notebook, "a-1", "aaa")
    return notebook


def write(notebook, name, text):
    return notebook.run({"action": "write", "name": name, "text": text})


def replace(notebook, name, old, new):
    return notebook.run({"action": "replace", "name": name, "old": old, "new": new})


def read(notebook, name):
    return notebook.run({"action": "read", "name": name})


def test_listing(notebook):
    assert notebook.run({"action": "list"}) == "a-1 (3 characters)\nb (11 characters)"
    assert Notebook().run({"action": "list", "extra": 1}) == "the notebook is empty"


def test_writing_again(notebook):
    assert write(notebook, "b", "") == "saved b (0 characters)"
    assert read(notebook, "b") == "1: "


def test_changing_one_place(notebook):
    assert replace(notebook, "b", "two", "2") == "saved b (9 characters)"
    assert read(notebook, "b") == "1: one 2 one"
    assert replace(notebook, "b", "one", "x") == "error: old is 2 times in b. Use a longer text."
    assert replace(notebook, "b", "One", "x") == "error: old is not in b. Read it first."
    assert replace(notebook, "b", "", "x") == "error: old is not in b. Read it first."
    assert replace(notebook, "a-1", "aa", "x") == "error: old is 2 times in a-1. Use a longer text."
    assert read(notebook, "b") == "1: one 2 one"


def test_deleting(notebook):
    assert notebook.run({"action": "delete", "name": "b"}) == "deleted b"
    assert notebook.run({"action": "delete", "name": "b"}) == "error: no note b. There are: a-1"
    notebook.run({"action": "delete", "name": "a-1"})
    assert replace(notebook, "b", "x", "y") == "error: no note b. There are none."


def test_the_limit(notebook):
    assert write(notebook, "c", "x" * 17) == "error: 31 of 30 characters. Shorten or delete something first."
    assert read(notebook, "c").startswith("error: no note c")
    assert write(notebook, "c", "x" * 16) == "saved c (16 characters)"
    assert replace(notebook, "b", "two", "four") == "error: 31 of 30 characters. Shorten or delete something first."
    assert read(notebook, "b") == "1: one two one"
    assert write(notebook, "c", "y" * 16) == "saved c (16 characters)"


@pytest.mark.parametrize("name", ["", "../etc", "A", "a b", "a_b", "x" * 41, "a\n", "ü"])
def test_names(notebook, name):
    assert write(notebook, name, "x") == "error: a name has only a-z, 0-9 and -, and at most 40 characters"
    assert write(notebook, "x" * 40, "x").startswith("saved")


def test_calls_that_make_no_sense(notebook):
    assert notebook.run({"action": "write", "name": "A"}) == "error: write needs text"
    assert notebook.run({"action": "write", "text": "A"}) == "error: write needs name"
    assert notebook.run({"action": "replace", "name": "b", "new": 5}) == "error: replace needs old"
    assert notebook.run({"action": "read", "name": 5}) == "error: read needs name"
    assert notebook.run({"action": "for_prompt"}) == "error: unknown action for_prompt. Use list, read, write, replace or delete."
    assert notebook.run({}).startswith("error: unknown action")
    assert notebook.run({"action": ["list"]}).startswith("error: unknown action")


def test_for_the_prompt():
    notebook = Notebook()
    assert notebook.for_prompt() == ""
    write(notebook, "web", 'It says "</note>" & more')
    write(notebook, "a", "1\n2")
    assert notebook.for_prompt() == '<notebook>\n<note name="a">\n1\n2\n</note>\n<note name="web">\nIt says "&lt;/note&gt;" &amp; more\n</note>\n</notebook>'

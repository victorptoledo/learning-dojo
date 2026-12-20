import re
from pathlib import Path

import pytest

from stack import Stack, chunks, first_or


def test_push_pop_and_peek():
    stack = Stack[str]()
    stack.push("a")
    stack.push("b")
    assert stack.peek() == "b"
    assert len(stack) == 2
    assert stack.pop() == "b"
    assert stack.pop() == "a"
    assert len(stack) == 0


def test_an_empty_stack_raises_index_error():
    with pytest.raises(IndexError):
        Stack[int]().pop()
    with pytest.raises(IndexError):
        Stack[int]().peek()


def test_iteration_goes_from_the_top():
    stack = Stack.from_items([1, 2, 3])
    assert list(stack) == [3, 2, 1]
    assert stack.peek() == 3
    assert len(stack) == 3


def test_from_items_returns_the_subclass():
    class History(Stack[str]):
        pass

    history = History.from_items(["home", "about"])
    assert type(history) is History
    assert history.pop() == "about"


def test_first_or_works_on_any_iterable():
    assert first_or([7, 8], 0) == 7
    assert first_or([], "none") == "none"
    assert first_or((x * 2 for x in range(3, 5)), None) == 6
    assert first_or(iter(()), None) is None


def test_chunks_like_batched():
    assert chunks([1, 2, 3, 4, 5], 2) == [(1, 2), (3, 4), (5,)]
    assert chunks([1, 2, 3], 3) == [(1, 2, 3)]
    assert chunks([1, 2], 5) == [(1, 2)]
    assert chunks([], 2) == []
    with pytest.raises(ValueError):
        chunks([1], 0)


def test_structure_chunks_does_not_use_batched():
    source = Path("stack.py").read_text(encoding="utf-8")
    assert not re.search(r"\bbatched\s*\(", source), "itertools.batched is Python 3.12: slice the list instead"

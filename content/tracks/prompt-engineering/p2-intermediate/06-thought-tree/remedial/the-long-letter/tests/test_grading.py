import pytest
from letter import NotShorter, Result, parts, summarize


def test_paragraphs_that_fit():
    assert parts("a b\n\n \n\nc d\n\te f\n\n\ng", 100) == ["a b\n\nc d\n\te f\n\ng"]
    assert parts("a b\n\nc d\n\ne", 2) == ["a b", "c d", "e"]
    assert parts("a b\n\nc d\n\ne", 3) == ["a b", "c d\n\ne"]
    assert parts(" \n\n ", 3) == []


def test_a_paragraph_that_is_too_large():
    text = "Hi you.\n\nIt rains. Who cares? I do!\nYes, a lot. Bye.\n\nEnd."
    assert parts(text, 4) == ["Hi you.", "It rains. Who cares?", "I do!", "Yes, a lot. Bye.", "End."]
    assert parts("Version 2.5 is out. It is new.", 5) == ["Version 2.5 is out.", "It is new."]


def test_a_sentence_that_is_too_large():
    assert parts("a b c d e f g. h i", 3) == ["a b c", "d e f", "g.", "h i"]
    assert parts("x y. a b c d e f g. h i", 3) == ["x y.", "a b c", "d e f", "g.", "h i"]


def test_no_part_is_too_large_and_no_word_is_lost():
    text = "\n\n".join(" ".join(f"w{i}{'.' if i % 7 == 0 else ''}" for i in range(n)) for n in (3, 40, 1, 9, 25))
    for limit in range(1, 45):
        found = parts(text, limit)
        assert all(1 <= len(part.split()) <= limit for part in found)
        assert " ".join(found).split() == text.split()


def test_a_short_text_is_one_call():
    prompts = []
    assert summarize("a b c", lambda p: prompts.append(p) or "x", 3) == Result("x", 1, 1)
    assert prompts == ["a b c"]


def test_more_than_two_levels():
    text = "\n\n".join(f"p{i} x x x" for i in range(9))
    prompts = []

    def model(prompt):
        prompts.append(prompt)
        return " ".join(prompt.split()[:2])

    assert summarize(text, model, 4) == Result("p0 x", 9 + 5 + 3 + 2 + 1, 5)
    assert prompts[:2] == ["p0 x x x", "p1 x x x"]
    assert prompts[9] == "p0 x\n\np1 x"


def test_a_model_that_talks_too_much():
    calls = []

    def echo(prompt):
        calls.append(prompt)
        return prompt

    with pytest.raises(NotShorter):
        summarize("a b\n\nc d", echo, 2)
    assert len(calls) == 2


def test_strange_input():
    assert summarize(" \n ", str.upper, 5) == Result("", 0, 0)
    for limit in (0, -1):
        with pytest.raises(ValueError):
            parts("a", limit)
        with pytest.raises(ValueError):
            summarize("", str.upper, limit)

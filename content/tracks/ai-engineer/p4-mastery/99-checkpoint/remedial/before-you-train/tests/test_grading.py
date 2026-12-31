import json

import pytest
from dataset import Example, duplicates, leaks, read, split

ROLES = {"s": "system", "u": "user", "a": "assistant", "b": "bot"}


def messages(text):
    """'u:Hi|a:Hello' is a question and an answer."""
    return [{"role": ROLES[part[0]], "content": part[2:]} for part in text.split("|")]


def example(line, text):
    return Example(line, messages(text))


def first_problem(line):
    examples, problems = read(line)
    assert len(examples) + len(problems) == 1
    return problems[0].removeprefix("line 1: ") if problems else "good"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("u:q|a:r", "good"),
        ("s:be kind|u:q|a:r|u:q2|a:r2", "good"),
        ("s:|u:|a:r", "good"),
        ("u:q|b:r", "unknown role: bot"),
        ("u:q|a:r|s:x|u:q|a:r", "roles out of order"),
        ("a:r", "roles out of order"),
        ("u:q|u:q|a:r", "roles out of order"),
        ("s:x|s:x|u:q|a:r", "roles out of order"),
        ("u:q|a:r|u:q", "must end with assistant"),
        ("s:only", "must end with assistant"),
        ("u:q|a: \n", "empty answer"),
        ("u:q|a:|u:q|a:r", "empty answer"),
    ],
)
def test_roles_and_answers(text, expected):
    assert first_problem(json.dumps({"messages": messages(text)})) == expected


@pytest.mark.parametrize(
    "data",
    [[], {}, 5, {"messages": []}, {"messages": "u"}, {"messages": ["u"]}, {"messages": [{"role": "user"}]}, {"messages": [{"role": "user", "content": None}]}, {"messages": [{"role": ["user"], "content": "x"}]}],
)
def test_no_messages(data):
    assert first_problem(json.dumps(data)) == "no messages"


def test_lines_count_from_one():
    good = json.dumps({"messages": messages("u:a\u2028b|a:r")}, ensure_ascii=False)
    examples, problems = read(f"\n{good}\n  \nx\r\n{good}\r\n[]")
    assert [e.line for e in examples] == [2, 5]
    assert problems == ["line 4: no JSON", "line 6: no messages"]


def test_the_same_again():
    examples = [example(1, "u:Hi  there|a:Yo"), example(3, "u:Hi there|a:Yo!"), example(4, "u:hi there |a:yo"), example(7, "u:HI THERE|a:YO"), example(8, "u:hi there|a:yo!")]
    assert duplicates(examples) == [(1, 4), (1, 7), (3, 8)]


def test_learned_by_heart():
    train = [example(1, "u:How are you?|a:x|u:And now?|a:y"), example(2, "u:What?|a:How old are you")]
    test = [
        example(1, "u:how are YOU|a:z"),
        example(2, "u:How old are you?|a:z"),
        example(3, "u:new|a:z|u:and, now|a:z"),
        example(4, "u:How are you?|a:z|u:new|a:z"),
    ]
    assert leaks(train, test) == [1, 3]


def test_dividing():
    examples = [example(i, f"u:question {i}|a:r") for i in range(1, 41)]
    train, test = split(examples, 0.25, seed=1)
    assert len(test) == 10
    assert sorted(e.line for e in train + test) == list(range(1, 41))
    assert [e.line for e in test] == sorted(e.line for e in test)
    assert [e.line for e in train] == sorted(e.line for e in train)
    assert split(examples, 0.25, seed=1) == (train, test)
    assert any(split(examples, 0.25, seed=s)[1] != test for s in range(2, 6))
    assert split(examples, 0, seed=1) == (examples, [])


def test_groups_stay_together():
    examples = [example(i, f"u:Question {i % 5}{'?' * (i % 3)}|a:answer {i}") for i in range(1, 31)]
    for seed in range(5):
        train, test = split(examples, 0.5, seed)
        assert len(test) == 12
        assert leaks(train, test) == []

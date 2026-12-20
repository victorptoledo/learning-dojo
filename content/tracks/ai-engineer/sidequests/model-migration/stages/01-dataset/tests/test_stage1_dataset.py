"""Stage 1 contract: fine-tuning data that is valid, unique and split without leaks."""

import pytest

from migration import check_example, count_tokens, dedupe, normalize, prepare, split


def chat(*turns, system=None):
    messages = [{"role": "system", "content": system}] if system else []
    roles = ["user", "assistant"]
    messages += [{"role": roles[i % 2], "content": t} for i, t in enumerate(turns)]
    return {"messages": messages}


def test_tokens_are_estimated_from_characters():
    assert count_tokens("") == 0
    assert count_tokens("abcd") == 1
    assert count_tokens("abcde") == 2


def test_a_good_example_has_no_problems():
    assert check_example(chat("Where is my order?", "It ships tomorrow.")) == []
    assert check_example(chat("Hi", "Hello", "Refund?", "Done.", system="Be brief.")) == []


def test_problems_are_named_by_message():
    assert check_example({}) == ["no messages"]
    assert check_example({"messages": []}) == ["no messages"]
    assert check_example({"messages": [{"role": "bot", "content": "x"}, {"role": "assistant", "content": "y"}]}) == [
        "message 1: unknown role 'bot'",
        "message 2: expected user, got assistant",
    ]
    assert check_example({"messages": [{"role": "user", "content": "  "}, {"role": "assistant", "content": "ok"}]}) == [
        "message 1: empty content"
    ]
    late_system = {"messages": [{"role": "user", "content": "a"}, {"role": "system", "content": "b"},
                                {"role": "assistant", "content": "c"}]}
    assert check_example(late_system) == ["message 2: system must come first"]
    assert check_example(chat("only a question")) == ["the last message must be the assistant's"]
    assert check_example(chat("q", "x" * 16_400)) == ["too long: 4101 tokens > 4096"]


def test_duplicates_ignore_case_spacing_and_punctuation():
    examples = [
        chat("Where is my order?", "It ships tomorrow."),
        chat("where is my order", "It ships   tomorrow!", system="Be brief."),
        chat("Where is my order?", "It shipped yesterday."),
    ]
    kept, dropped = dedupe(examples)
    assert kept == [examples[0], examples[2]]
    assert dropped == 1
    assert normalize("It ships   tomorrow!") == "it ships tomorrow"


def test_a_group_never_straddles_the_split():
    examples = [dict(chat(f"q{i}", f"a{i}"), customer=f"c{i % 40}") for i in range(400)]
    train, evaluation = split(examples, lambda e: e["customer"], eval_share=0.2)
    assert len(train) + len(evaluation) == 400
    assert {e["customer"] for e in train}.isdisjoint({e["customer"] for e in evaluation})
    assert 0 < len(evaluation) < 200
    again, _ = split(examples, lambda e: e["customer"], eval_share=0.2)
    assert again == train
    assert split(examples, lambda e: e["customer"], eval_share=0) == (examples, [])
    with pytest.raises(ValueError):
        split(examples, lambda e: e["customer"], eval_share=1)


def test_the_preparation_report():
    examples = [
        chat("Where is my order?", "It ships tomorrow."),
        chat("where is my order", "It ships tomorrow"),
        chat("question only"),
        chat("Can I return it?", "Yes, within 30 days."),
    ]
    report = prepare(examples, lambda e: e["messages"][0]["content"], eval_share=0)
    assert report == {
        "received": 4,
        "invalid": {2: ["the last message must be the assistant's"]},
        "duplicates": 1,
        "train": 2,
        "eval": 0,
        "train_tokens": 5 + 5 + 4 + 5,
    }

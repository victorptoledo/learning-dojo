"""Stage 3 contract: list variables, count_tokens and Template.fit within a budget."""

from pathlib import Path

import pytest

from promptkit import TemplateError, count_tokens, load

RAG = """---
name: answer
version: 1
variables: question, docs[]
---
## system
Answer from the documents only.

## user
<documents>
{{ docs | xml }}
</documents>
{{question}}
"""


def template(tmp_path: Path, text: str = RAG):
    path = tmp_path / "t.prompt"
    path.write_text(text, encoding="utf-8")
    return load(path)


def total(messages: list[dict]) -> int:
    return sum(count_tokens(message["content"]) for message in messages)


def test_count_tokens_rounds_up():
    assert [count_tokens(text) for text in ("", "a", "abcd", "abcde", "x" * 400)] == [0, 1, 1, 2, 100]


def test_a_list_variable_joins_its_items(tmp_path):
    messages = template(tmp_path).render({"question": "Why?", "docs": ["one <a>", "two"]})
    assert messages[1]["content"] == "<documents>\none &lt;a&gt;\n\ntwo\n</documents>\nWhy?"


def test_a_list_variable_is_optional(tmp_path):
    t = template(tmp_path)
    assert t.variables["docs"] == ""
    assert t.render({"question": "Why?"})[1]["content"] == "<documents>\n\n</documents>\nWhy?"


def test_a_list_variable_needs_a_list_of_strings(tmp_path):
    with pytest.raises(TemplateError) as caught:
        template(tmp_path).render({"question": "q", "docs": "just text"})
    assert caught.value.problems == ["variable 'docs' must be a list of strings"]
    with pytest.raises(TemplateError):
        template(tmp_path).render({"question": "q", "docs": ["ok", 3]})


def test_everything_fits_in_a_large_budget(tmp_path):
    docs = ["a" * 40, "b" * 40]
    fitted = template(tmp_path).fit({"question": "Why?", "docs": docs}, 1000)
    assert fitted.dropped == {}
    assert fitted.messages == template(tmp_path).render({"question": "Why?", "docs": docs})
    assert fitted.tokens == total(fitted.messages)


def test_the_last_documents_are_dropped_first(tmp_path):
    t = template(tmp_path)
    docs = ["first " + "a" * 200, "second " + "b" * 200, "third " + "c" * 200]
    budget = total(t.render({"question": "Why?", "docs": docs[:2]}))
    fitted = t.fit({"question": "Why?", "docs": docs}, budget)
    assert fitted.dropped == {"docs": 1}
    assert "second" in fitted.messages[1]["content"] and "third" not in fitted.messages[1]["content"]
    assert fitted.tokens == budget


def test_the_budget_is_never_exceeded(tmp_path):
    t = template(tmp_path)
    docs = [f"doc {n} " + "z" * (37 * n) for n in range(1, 9)]
    for budget in (40, 75, 150, 300, 600):
        fitted = t.fit({"question": "How?", "docs": docs}, budget)
        assert fitted.tokens <= budget
        kept = len(docs) - fitted.dropped.get("docs", 0)
        assert fitted.messages == t.render({"question": "How?", "docs": docs[:kept]})


def test_the_last_declared_list_shrinks_first(tmp_path):
    text = "---\nname: two\nversion: 1\nvariables: q, notes[], docs[]\n---\n## user\n{{notes}}|{{docs}}|{{q}}\n"
    t = template(tmp_path, text)
    values = {"q": "?", "notes": ["n" * 40, "m" * 40], "docs": ["d" * 40, "e" * 40]}
    budget = total(t.render({"q": "?", "notes": values["notes"][:1], "docs": []}))
    fitted = t.fit(values, budget)
    assert fitted.dropped == {"docs": 2, "notes": 1}


def test_too_small_a_budget_says_how_much_is_needed(tmp_path):
    t = template(tmp_path)
    floor = total(t.render({"question": "Why?"}))
    with pytest.raises(TemplateError) as caught:
        t.fit({"question": "Why?", "docs": ["x" * 100]}, floor - 1)
    assert caught.value.problems == [f"needs {floor} tokens, budget is {floor - 1}"]


def test_fit_checks_the_values_first(tmp_path):
    with pytest.raises(TemplateError) as caught:
        template(tmp_path).fit({"docs": []}, 1000)
    assert caught.value.problems == ["missing variable 'question'"]


def test_fit_leaves_the_callers_list_alone(tmp_path):
    docs = ["a" * 400, "b" * 400]
    template(tmp_path).fit({"question": "q", "docs": docs}, 60)
    assert docs == ["a" * 400, "b" * 400]

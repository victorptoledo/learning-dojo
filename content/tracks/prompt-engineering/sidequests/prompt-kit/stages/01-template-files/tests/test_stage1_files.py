"""Stage 1 contract: load() reads a template file and finds every problem; render() fills it."""

from pathlib import Path

import pytest

from promptkit import TemplateError, load

SUMMARIZE = """---
name: summarize
version: 3
variables: text, audience=engineers
---
## system
You write short summaries for {{audience}}.

## user
<text>
{{ text }}
</text>
"""


def write(folder: Path, text: str, name: str = "t.prompt") -> Path:
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return path


def problems(folder: Path, text: str) -> list[str]:
    with pytest.raises(TemplateError) as caught:
        load(write(folder, text))
    return caught.value.problems


def test_load_reads_the_header(tmp_path):
    template = load(write(tmp_path, SUMMARIZE))
    assert (template.name, template.version) == ("summarize", 3)
    assert template.variables == {"text": None, "audience": "engineers"}
    assert list(template.variables) == ["text", "audience"]


def test_render_makes_one_message_per_section(tmp_path):
    template = load(write(tmp_path, SUMMARIZE))
    assert template.render({"text": "Rust 2027 ships."}) == [
        {"role": "system", "content": "You write short summaries for engineers."},
        {"role": "user", "content": "<text>\nRust 2027 ships.\n</text>"},
    ]


def test_defaults_can_be_overridden_and_empty(tmp_path):
    template = load(write(tmp_path, "---\nname: a\nversion: 1\nvariables: q, tone=\n---\n## user\n{{tone}}{{q}}\n"))
    assert template.render({"q": "hi"})[0]["content"] == "hi"
    assert template.render({"q": "hi", "tone": "Kindly: "})[0]["content"] == "Kindly: hi"


def test_assistant_sections_are_few_shot_turns(tmp_path):
    text = "---\nname: a\nversion: 2\nvariables: q\n---\n## user\n2+2\n## assistant\n4\n\n## user\n{{q}}\n"
    messages = load(write(tmp_path, text)).render({"q": "3+3"})
    assert [m["role"] for m in messages] == ["user", "assistant", "user"]
    assert messages[1]["content"] == "4"


def test_values_go_in_literally(tmp_path):
    template = load(write(tmp_path, SUMMARIZE))
    content = template.render({"text": "{{audience}} and {{text}}"})[1]["content"]
    assert content == "<text>\n{{audience}} and {{text}}\n</text>"


def test_a_missing_file(tmp_path):
    with pytest.raises(TemplateError) as caught:
        load(tmp_path / "nope.prompt")
    assert caught.value.problems == [f"no such file: {tmp_path / 'nope.prompt'}"]


def test_a_file_without_a_header(tmp_path):
    assert problems(tmp_path, "## user\nhi\n")[0] == "the file must start with a --- header"


def test_a_header_that_never_closes(tmp_path):
    assert "the header has no closing ---" in problems(tmp_path, "---\nname: a\nversion: 1\n## user\nhi\n")


def test_header_problems(tmp_path):
    found = problems(tmp_path, "---\nname: Big Name\nversion: 0\nowner: me\n---\n## user\nhi\n")
    assert found == [
        "unknown header key 'owner'",
        "the header needs a name (lowercase letters, digits and -)",
        "the header needs a version (a whole number from 1)",
    ]


def test_a_bad_variable_name(tmp_path):
    found = problems(tmp_path, "---\nname: a\nversion: 1\nvariables: ok, 2fast\n---\n## user\n{{ok}}\n")
    assert found == ["bad variable name '2fast'"]


def test_section_problems_in_file_order(tmp_path):
    found = problems(tmp_path, "---\nname: a\nversion: 1\n---\nstray text\n## user\nhi\n## tool\nx\n## system\ny\n")
    assert found == ["text before the first section", "unknown section 'tool'", "system must be the first section"]


def test_a_template_needs_a_user_section(tmp_path):
    assert problems(tmp_path, "---\nname: a\nversion: 1\n---\n## system\nhi\n") == ["no user section"]


def test_undeclared_then_unused_variables(tmp_path):
    text = "---\nname: a\nversion: 1\nvariables: a, b=1, c\n---\n## user\n{{ z }} {{a}} {{y}} {{z}}\n"
    assert problems(tmp_path, text) == [
        "undeclared variable 'z'",
        "undeclared variable 'y'",
        "unused variable 'b'",
        "unused variable 'c'",
    ]


def test_every_problem_at_once(tmp_path):
    text = "---\nname: a\nversion: x\n---\n## tool\n{{q}}\n"
    assert problems(tmp_path, text) == [
        "the header needs a version (a whole number from 1)",
        "unknown section 'tool'",
        "no user section",
    ]


def test_render_problems_all_at_once(tmp_path):
    template = load(write(tmp_path, "---\nname: a\nversion: 1\nvariables: a, b, c=1\n---\n## user\n{{a}}{{b}}{{c}}\n"))
    with pytest.raises(TemplateError) as caught:
        template.render({"c": 5, "zz": "x", "aa": "y"})
    assert caught.value.problems == [
        "missing variable 'a'",
        "missing variable 'b'",
        "unexpected variable 'aa'",
        "unexpected variable 'zz'",
        "variable 'c' must be a string",
    ]


def test_template_error_is_an_exception_with_problems():
    error = TemplateError(["one", "two"])
    assert isinstance(error, Exception)
    assert error.problems == ["one", "two"]

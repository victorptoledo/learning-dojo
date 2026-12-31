import pytest
from lint import lint


def found(prompt):
    return [f"{f.line} {f.rule} {f.text}" for f in lint(prompt)]


def test_a_clear_prompt():
    assert found("You sort letters.\n\n<letter>\nHi\n</letter>\n\nAnswer with one word: bill or other.") == []
    assert found("") == []


def test_vague_words():
    assert found("Use an Appropriate tone, etc.") == ["1 vague Appropriate"]
    assert found("Add sources as needed.\nThe goods are handsome, properly.") == ["1 vague as needed", "2 vague properly"]


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Don't guess.", ["1 only-no Don't"]),
        ("  - do not guess", ["1 only-no do not"]),
        ("12. Avoid long words", ["1 only-no Avoid"]),
        ("Do not guess. Ask instead.", []),
        ("Never guess; ask.", []),
        ("Never use lists, but short paragraphs.", []),
        ("Do not translate: copy the text.", []),
        ("You can never know.", []),
        ("Avoidance is a topic.", []),
    ],
)
def test_only_no(line, expected):
    assert found(line) == expected


def test_shouting():
    assert found("This is VERY IMPORTANT NOW and URGENT.") == ["1 shouting VERY IMPORTANT"]
    assert found("Return JSON only.\nUse JSON, HTML or YAML.") == []
    assert found("READ  THIS") == ["1 shouting READ  THIS"]


@pytest.mark.parametrize("part", ["TODO", "XXX", "{{name}}", "{{ name }}", "<insert name here>", "[Insert text]", "[INSERT]"])
def test_placeholders(part):
    assert f"1 placeholder {part}" in found(f"Hello {part}, how are you?")


def test_only_the_first_place_in_a_line():
    assert found("A good and nice {{a}} and {{b}}.") == ["1 placeholder {{a}}", "1 vague good"]


def test_tags():
    assert found("<a>\n<b>x</b>\n</a>\n<a>y</a>") == []
    assert found("<doc>\ntext\n<doc>\n</doc>") == ["1 open-tag <doc>"]
    assert found("text </doc>\n<doc>\n<my-tag_2>") == ["1 open-tag </doc>", "2 open-tag <doc>", "3 open-tag <my-tag_2>"]
    assert found("if a < b and c > d, <not a tag>") == []


def test_contradictions():
    assert found("Be detailed.\nBe formal.\n\nBe short. Be casual, formal.") == ["4 contradiction short and detailed"]
    assert found("Be FORMAL.\nBe short.\nBe casual.\nNo casually short, detailed notes.") == ["3 contradiction formal and casual", "4 contradiction short and detailed"]


def test_examples_can_be_about_anything():
    prompt = "Sort it.\n<example>\nDo not call me. A nice day, TODO!\n<b>\n</example>\nBe nice."
    assert found(prompt) == ["4 open-tag <b>", "6 vague nice"]
    assert found("Be short.\n<example>detailed</example>\nEnd.") == []

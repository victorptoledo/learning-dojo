"""Stage 2 contract: flags from TOML, every problem at once."""

import pytest

from flagship.config import ConfigError, load_flags
from flagship.rules import Flag, Rule

GOOD = """
[flags.new-checkout]
variants = { on = true, off = false }
default = "off"
rollout = { on = 25, off = 75 }

[[flags.new-checkout.rules]]
attribute = "country"
op = "in"
value = ["BR", "PT"]
variant = "on"

[[flags.new-checkout.rules]]
attribute = "age"
op = "at_least"
value = 65
variant = "on"

[flags.banner]
enabled = false
variants = { short = "Hi", long = "Hello there", none = "" }
default = "short"
off_variant = "none"
"""


def paths(text: str) -> list[str]:
    with pytest.raises(ConfigError) as caught:
        load_flags(text)
    problems = caught.value.problems
    assert str(caught.value) == "\n".join(problems)
    return [problem.split(": ", 1)[0] for problem in problems]


def test_a_good_file_gives_flags_in_order():
    flags = load_flags(GOOD)
    assert list(flags) == ["new-checkout", "banner"]
    assert flags["new-checkout"] == Flag(
        key="new-checkout",
        variants={"on": True, "off": False},
        default="off",
        rules=(Rule("country", "in", ("BR", "PT"), "on"), Rule("age", "at_least", 65, "on")),
        rollout=(("on", 25), ("off", 75)),
    )
    assert flags["banner"] == Flag("banner", {"short": "Hi", "long": "Hello there", "none": ""},
                                   "short", enabled=False, off_variant="none")


def test_an_empty_file_has_no_flags():
    assert load_flags("") == {}
    assert load_flags("[flags]\n") == {}


def test_toml_syntax_errors_are_one_problem():
    assert paths("[flags.x\n") == ["toml"]


def test_every_problem_is_reported_with_its_path():
    text = """
color = "blue"

[flags.Bad_Key]
variants = { a = 1 }
default = "a"

[flags.f1]
variants = { on = true, off = false }
default = "maybe"
enabled = "yes"
owner = "team-a"
rollout = { on = 50, off = 40 }

[flags.f2]
variants = {}
default = "on"

[flags.f3]
variants = { on = 1, off = 0 }
default = "off"
off_variant = "gone"
rollout = { on = 101, never = 0 }

[[flags.f3.rules]]
attribute = ""
op = "like"
value = "x"
variant = "on"

[[flags.f3.rules]]
attribute = "age"
op = "at_least"
value = "65"
variant = "maybe"
extra = 1

[[flags.f3.rules]]
attribute = "tier"
op = "in"
value = []
variant = "on"
"""
    assert paths(text) == [
        "color",
        "flags.Bad_Key",
        "flags.f1.owner",
        "flags.f1.enabled",
        "flags.f1.default",
        "flags.f1.rollout",
        "flags.f2.variants",
        "flags.f3.off_variant",
        "flags.f3.rules[0].attribute",
        "flags.f3.rules[0].op",
        "flags.f3.rules[1].extra",
        "flags.f3.rules[1].value",
        "flags.f3.rules[1].variant",
        "flags.f3.rules[2].value",
        "flags.f3.rollout.on",
        "flags.f3.rollout.never",
    ]


def test_problem_messages_name_the_value():
    with pytest.raises(ConfigError) as caught:
        load_flags('[flags.f]\nvariants = { on = 1 }\ndefault = "maybe"\n')
    assert caught.value.problems == ["flags.f.default: unknown variant 'maybe'"]


def test_values_must_suit_the_operator():
    base = '[flags.f]\nvariants = { on = 1, off = 0 }\ndefault = "off"\n[[flags.f.rules]]\n'
    rule = 'attribute = "a"\nvariant = "on"\n'
    assert load_flags(base + rule + 'op = "equals"\nvalue = true\n')["f"].rules[0].value is True
    assert load_flags(base + rule + 'op = "in"\nvalue = [1, "x"]\n')["f"].rules[0].value == (
        1, "x")
    assert paths(base + rule + 'op = "starts_with"\nvalue = 3\n') == ["flags.f.rules[0].value"]
    assert paths(base + rule + 'op = "equals"\nvalue = [1]\n') == ["flags.f.rules[0].value"]
    assert paths(base + rule + 'op = "at_least"\nvalue = 1.5\n') == ["flags.f.rules[0].value"]
    assert paths(base + rule + 'op = "at_least"\nvalue = true\n') == ["flags.f.rules[0].value"]
    assert paths(base + rule + 'op = "in"\nvalue = [[1]]\n') == ["flags.f.rules[0].value"]


def test_rollouts_must_add_up_to_a_hundred():
    base = '[flags.f]\nvariants = { a = 1, b = 2 }\ndefault = "a"\n'
    assert load_flags(base + "rollout = { a = 100, b = 0 }\n")["f"].rollout == (("a", 100),
                                                                                 ("b", 0))
    assert paths(base + "rollout = { a = 30 }\n") == ["flags.f.rollout"]
    assert paths(base + 'rollout = { a = "50", b = 50 }\n') == ["flags.f.rollout.a"]
    assert paths(base + "rollout = { a = true, b = 100 }\n") == ["flags.f.rollout.a"]

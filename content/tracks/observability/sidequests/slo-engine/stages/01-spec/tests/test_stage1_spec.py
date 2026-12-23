import pytest
from slo import SpecError, load_spec

GOOD = """
[[slo]]
name = "checkout"
service = "shop"
owner = "team-payments"
objective = 99.9
"""


def errors(text):
    with pytest.raises(SpecError) as caught:
        load_spec(text)
    return caught.value.errors


def test_stage1_defaults():
    slos = load_spec(GOOD)
    assert list(slos) == ["checkout"]
    slo = slos["checkout"]
    assert (slo.service, slo.owner, slo.objective) == ("shop", "team-payments", 99.9)
    assert (slo.window_days, slo.kind, slo.slice_good, slo.min_bad) == (30, "events", None, 1)
    assert slo.allowed == 0.001


def test_stage1_all_fields_and_order():
    text = """
    [[slo]]
    name = "probe-eu2"
    service = "edge"
    owner = "sre"
    objective = 99
    window_days = 7
    kind = "slices"
    slice_good = 95.0
    min_bad = 3
    """
    slos = load_spec(text + GOOD)
    assert list(slos) == ["probe-eu2", "checkout"]
    slo = slos["probe-eu2"]
    assert (slo.window_days, slo.kind, slo.slice_good, slo.min_bad) == (7, "slices", 95.0, 3)
    assert slo.allowed == 0.01


def test_stage1_every_problem_at_once():
    text = """
    [[slo]]
    name = "Check Out"
    service = " "
    objective = 100
    window_days = 91
    kind = "minutes"
    min_bad = 0
    windw = 7
    alpha = 1

    [[slo]]
    service = "shop"
    owner = "me"
    objective = 0
    """
    assert errors(text) == [
        "Check Out: name must be lower case words with hyphens",
        "Check Out: service is missing",
        "Check Out: owner is missing",
        "Check Out: objective must be a percentage between 0 and 100, both excluded",
        "Check Out: window_days must be a whole number from 1 to 90",
        "Check Out: kind must be events or slices",
        "Check Out: min_bad must be a whole number from 1",
        "Check Out: unknown field alpha",
        "Check Out: unknown field windw",
        "slo 2: name must be lower case words with hyphens",
        "slo 2: objective must be a percentage between 0 and 100, both excluded",
    ]


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ('kind = "slices"', "slice_good must be a percentage above 0 when kind is slices"),
        ('kind = "slices"\nslice_good = 101', "slice_good must be a percentage above 0 when kind is slices"),
        ("slice_good = 95", "slice_good is only for slices"),
        ("window_days = true", "window_days must be a whole number from 1 to 90"),
        ("window_days = 7.5", "window_days must be a whole number from 1 to 90"),
        ('min_bad = "3"', "min_bad must be a whole number from 1"),
    ],
)
def test_stage1_single_problems(line, problem):
    assert errors(GOOD + line) == [f"checkout: {problem}"]


def test_stage1_objective_must_be_a_number():
    for value in ("true", '"99.9"'):
        [problem] = errors(GOOD.replace("99.9", value))
        assert problem.startswith("checkout: objective must be")


def test_stage1_the_same_name_twice():
    assert errors(GOOD + GOOD) == ["checkout: the name is used twice"]


def test_stage1_not_a_specification():
    [problem] = errors("[[slo]\nname")
    assert problem.startswith("not TOML")
    for text in ("", "slo = 5", "[slo]\nname = 'x'"):
        assert errors(text) == ["no [[slo]] found"]

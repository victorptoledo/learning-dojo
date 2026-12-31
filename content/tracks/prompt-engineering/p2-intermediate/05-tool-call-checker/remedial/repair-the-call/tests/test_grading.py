import copy

import pytest
from repair import Repaired, repair


def value(schema, given):
    """What becomes of one value: ('ok' or 'problem', the value, the text)."""
    result = repair({"x": given}, {"type": "object", "properties": {"x": schema}, "required": ["x"]})
    [*texts] = result.notes + result.problems
    return "problem" if result.problems else "ok", result.arguments["x"], texts[0] if texts else ""


@pytest.mark.parametrize(
    ("kind", "given", "better"),
    [
        ("integer", " 5 ", 5),
        ("integer", "-7", -7),
        ("integer", "1,000", 1000),
        ("integer", 5.0, 5),
        ("integer", "5.0", 5),
        ("number", "2.50", 2.5),
        ("number", "3", 3),
        ("boolean", "Yes", True),
        ("boolean", "FALSE", False),
        ("boolean", "no", False),
        ("string", 1234, "1234"),
        ("string", 2.5, "2.5"),
    ],
)
def test_obvious_values(kind, given, better):
    status, got, note = value({"type": kind}, given)
    assert (status, repr(got)) == ("ok", repr(better))
    assert note == f"x: {given!r} → {better!r}"


@pytest.mark.parametrize(
    ("kind", "given"),
    [("integer", "five"), ("integer", 5.5), ("integer", "5.5"), ("integer", "5 or 6"), ("integer", "10,00"), ("integer", ""), ("integer", True), ("number", "1.2.3"), ("number", False), ("boolean", "maybe"), ("boolean", 1), ("string", True), ("string", ["a"]), ("object", "x")],
)
def test_real_mistakes(kind, given):
    assert value({"type": kind}, given) == ("problem", given, f"x: expected {kind}, got {given!r}")


def test_good_values_have_no_note():
    for kind, given in [("integer", 5), ("number", 5), ("number", 2.5), ("boolean", True), ("string", "5"), ("array", []), ("object", {})]:
        assert value({"type": kind}, given) == ("ok", given, "")


def test_one_of_some_texts():
    unit = {"type": "string", "enum": ["km", "mi"]}
    assert value(unit, " KM") == ("ok", "km", "x: ' KM' → 'km'")
    assert value(unit, "cm") == ("problem", "cm", "x: expected one of km, mi, got 'cm'")
    assert value({"type": "string", "enum": ["A", "a"]}, "a")[0] == "ok"
    assert value({"type": "string", "enum": ["A", "a"]}, " a")[0] == "problem"


def test_a_value_alone():
    assert value({"type": "array", "items": {"type": "string"}}, "a") == ("ok", ["a"], "x: 'a' → ['a']")
    assert value({"type": "array", "items": {"type": "integer"}}, "a")[0] == "problem"


def test_names():
    schema = {"type": "object", "properties": {"user_id": {"type": "integer"}, "x": {"type": "string"}}, "required": ["user_id", "x"]}
    assert repair({"User-ID": "7", "x": "a"}, schema) == Repaired({"user_id": 7, "x": "a"}, ["User-ID → user_id", "user_id: '7' → 7"])
    both = repair({"userId": 1, "UserID": 2}, schema)
    assert both.problems == ["user_id: missing", "x: missing", "UserID: unknown argument", "userId: unknown argument"]
    assert both.arguments == {"userId": 1, "UserID": 2}
    assert repair({"user_id": 1, "userId": 2, "x": "a"}, schema).problems == ["userId: unknown argument"]


def test_null():
    schema = {"type": "object", "properties": {"a": {"type": "string"}, "b": {"type": "string"}}, "required": ["a"]}
    assert repair({"a": None, "b": None}, schema) == Repaired({"a": None}, ["b: left out null"], ["a: expected string, got None"])


def test_a_destructive_tool():
    schema = {"type": "object", "properties": {"days": {"type": "integer"}, "path": {"type": "string"}}, "required": ["days", "path"]}
    given = {"Days": "30"}
    before = copy.deepcopy(given)
    assert repair(given, schema, strict=True) == Repaired(given, [], ["path: missing", "not repaired: Days → days", "not repaired: days: '30' → 30"])
    assert given == before
    repair(given, schema)
    assert given == before
    assert repair({"days": 1, "path": "a"}, schema, strict=True) == Repaired({"days": 1, "path": "a"})

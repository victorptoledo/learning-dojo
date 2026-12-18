"""Stage 1 contract: tools with schemas, validated calls, and errors the model can act on."""

import pytest

from harness import Tool, call_tool, tool_definitions, validate

BOOKING = {
    "type": "object",
    "properties": {
        "city": {"type": "string"},
        "nights": {"type": "integer", "minimum": 1, "maximum": 30},
        "room": {"type": "string", "enum": ["single", "double"]},
        "guests": {"type": "array", "items": {"type": "string"}},
        "breakfast": {"type": "boolean"},
    },
    "required": ["city", "nights"],
    "additionalProperties": False,
}


def test_valid_input_has_no_errors():
    assert (
        validate(
            BOOKING,
            {
                "city": "Porto",
                "nights": 2,
                "room": "double",
                "guests": ["Ana"],
                "breakfast": True,
            },
        )
        == []
    )
    assert validate({"type": "number"}, 2.5) == []
    assert validate({"type": "number"}, 2) == []
    assert validate({}, "anything") == []


def test_every_error_is_reported_with_its_path():
    errors = validate(
        BOOKING, {"nights": 0, "room": "suite", "guests": ["Ana", 7], "pets": True}
    )
    assert errors == [
        "$.city: required",
        "$.nights: must be at least 1",
        "$.room: must be one of single, double",
        "$.guests[1]: expected string",
        "$.pets: not allowed",
    ]


@pytest.mark.parametrize(
    ("schema", "value", "error"),
    [
        ({"type": "integer"}, "3", "$: expected integer"),
        ({"type": "integer"}, 3.0, "$: expected integer"),
        ({"type": "integer"}, True, "$: expected integer"),
        ({"type": "number"}, False, "$: expected number"),
        ({"type": "object"}, [], "$: expected object"),
        ({"type": "integer", "maximum": 30}, 31, "$: must be at most 30"),
    ],
)
def test_types_are_strict(schema, value, error):
    assert validate(schema, value) == [error]


def weather(city):
    if city == "Atlantis":
        raise LookupError("no such city")
    return {"city": city, "sky": "sunny", "c": 21}


TOOLS = [
    Tool(
        "weather",
        "Current weather for a city.",
        {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
        weather,
    ),
    Tool("book", "Book a hotel.", BOOKING, lambda **kw: "booked"),
]


def test_tool_definitions_are_sorted_for_a_stable_prompt():
    assert tool_definitions(TOOLS) == [
        {"name": "book", "description": "Book a hotel.", "input_schema": BOOKING},
        {
            "name": "weather",
            "description": "Current weather for a city.",
            "input_schema": TOOLS[0].parameters,
        },
    ]


def call(name, **kw):
    return {"type": "tool_use", "id": "toolu_1", "name": name, "input": kw}


def test_call_tool_results():
    assert call_tool(TOOLS, call("weather", city="Porto")) == {
        "type": "tool_result",
        "tool_use_id": "toolu_1",
        "content": '{"c": 21, "city": "Porto", "sky": "sunny"}',
        "is_error": False,
    }
    assert call_tool(TOOLS, call("book", city="Porto", nights=2))["content"] == "booked"


def test_errors_go_back_to_the_model():
    assert (
        call_tool(TOOLS, call("flights", to="Rome"))["content"]
        == "unknown tool 'flights'; available: book, weather"
    )
    invalid = call_tool(TOOLS, call("book", city="Porto"))
    assert (
        invalid["is_error"]
        and invalid["content"] == "invalid input: $.nights: required"
    )
    failed = call_tool(TOOLS, call("weather", city="Atlantis"))
    assert failed == {
        "type": "tool_result",
        "tool_use_id": "toolu_1",
        "content": "error: no such city",
        "is_error": True,
    }

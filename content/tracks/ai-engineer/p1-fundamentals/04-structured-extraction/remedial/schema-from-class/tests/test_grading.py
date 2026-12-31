from dataclasses import dataclass, field
from typing import Literal, Optional

import pytest
from forms import build, schema_of


@dataclass
class Step:
    text: str
    minutes: int


@dataclass(frozen=True)
class Recipe:
    title: str = field(metadata={"description": "Short, without the word recipe"})
    size: Literal["small", "large"]
    steps: list[Step]
    rating: float | None = None
    tags: list[str] = field(default_factory=list)
    vegan: "bool" = False
    drink: Optional[Step] = field(default=None, metadata={"description": "What fits"})


SOUP = {"title": "Soup", "size": "small", "steps": [{"text": "Cut", "minutes": 5}, {"text": "Cook", "minutes": 20}]}


def test_the_schema_of_a_recipe():
    schema = schema_of(Recipe)
    step = {
        "type": "object",
        "properties": {"text": {"type": "string"}, "minutes": {"type": "integer"}},
        "required": ["text", "minutes"],
        "additionalProperties": False,
    }
    assert schema["required"] == ["title", "size", "steps"]
    assert schema["properties"] == {
        "title": {"type": "string", "description": "Short, without the word recipe"},
        "size": {"type": "string", "enum": ["small", "large"]},
        "steps": {"type": "array", "items": step},
        "rating": {"anyOf": [{"type": "number"}, {"type": "null"}]},
        "tags": {"type": "array", "items": {"type": "string"}},
        "vegan": {"type": "boolean"},
        "drink": {"anyOf": [step, {"type": "null"}], "description": "What fits"},
    }


def test_types_without_a_schema():
    @dataclass
    class Odd:
        fine: str
        when: complex

    with pytest.raises(TypeError, match="when"):
        schema_of(Odd)


def test_objects_inside_of_objects():
    recipe = build(Recipe, SOUP)
    assert recipe == Recipe("Soup", "small", [Step("Cut", 5), Step("Cook", 20)])
    full = build(Recipe, SOUP | {"rating": 4, "tags": ["hot"], "vegan": True, "drink": {"text": "Tea", "minutes": 3}})
    assert full.drink == Step("Tea", 3)
    assert isinstance(full.rating, float)
    assert build(Recipe, SOUP | {"rating": None, "drink": None}) == recipe


def test_default_lists_are_not_shared():
    build(Recipe, SOUP).tags.append("x")
    assert build(Recipe, SOUP).tags == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"title": 5}, "title: expected string"),
        ({"size": "huge"}, "size: expected one of small, large"),
        ({"size": ["small"]}, "size: expected one of small, large"),
        ({"steps": {}}, "steps: expected array"),
        ({"steps": ["Cut"]}, "steps[0]: expected object"),
        ({"steps": [SOUP["steps"][0], {"text": "Cook", "minutes": "20"}]}, "steps[1].minutes: expected integer"),
        ({"steps": [{"text": "Cook", "minutes": True}]}, "steps[0].minutes: expected integer"),
        ({"steps": [{"text": "Cook", "minutes": 1.0}]}, "steps[0].minutes: expected integer"),
        ({"rating": True}, "rating: expected number"),
        ({"rating": "4"}, "rating: expected number"),
        ({"vegan": 1}, "vegan: expected boolean"),
        ({"vegan": None}, "vegan: expected boolean"),
        ({"tags": ["a", None]}, "tags[1]: expected string"),
        ({"drink": {"text": "Tea"}}, "drink.minutes: missing"),
        ({"color": "red", "title": 5}, "color: unknown field"),
        ({"steps": [{"text": "x", "minutes": 1, "who": "me"}]}, "steps[0].who: unknown field"),
    ],
)
def test_problems_with_their_path(change, message):
    with pytest.raises(ValueError) as error:
        build(Recipe, SOUP | change)
    assert str(error.value) == message


def test_missing_before_everything_else():
    with pytest.raises(ValueError, match="^size: missing$"):
        build(Recipe, {"title": 5, "color": "red"})
    with pytest.raises(ValueError):
        build(Recipe, ["Soup"])

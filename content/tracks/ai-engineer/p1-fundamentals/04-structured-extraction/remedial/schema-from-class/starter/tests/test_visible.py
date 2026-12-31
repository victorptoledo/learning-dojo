from dataclasses import dataclass

from forms import build, schema_of


@dataclass
class Song:
    title: str
    seconds: int = 0


def test_a_song():
    assert schema_of(Song) == {
        "type": "object",
        "properties": {"title": {"type": "string"}, "seconds": {"type": "integer"}},
        "required": ["title"],
        "additionalProperties": False,
    }
    assert build(Song, {"title": "Help!"}) == Song("Help!", 0)

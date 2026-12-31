from repair import Repaired, repair

SCHEMA = {"type": "object", "properties": {"count": {"type": "integer"}, "user_id": {"type": "string"}}, "required": ["count"]}


def test_a_text_and_another_name():
    assert repair({"count": "5", "userId": "ada"}, SCHEMA) == Repaired({"count": 5, "user_id": "ada"}, ["count: '5' → 5", "userId → user_id"])

"""Stage 1 contract: notes with keys, kinds, versions, expiry and a file."""

import json
from datetime import UTC, datetime, timedelta

import pytest
from memory import KINDS, Memory, Note

T0 = datetime(2026, 5, 4, 9, 0, tzinfo=UTC)


def remember(memory, key, text, at=T0, kind="fact", importance=3, source="chat-1"):
    return memory.remember(
        key, text, kind=kind, importance=importance, at=at, source=source
    )


def test_remember_and_get():
    memory = Memory()
    note = remember(memory, "customer.plan", "  On the Team plan since March.  ")
    assert note == Note(
        "customer.plan", "On the Team plan since March.", "fact", 3, T0, "chat-1"
    )
    assert memory.get("customer.plan", now=T0) == note
    assert memory.get("customer.name", now=T0) is None


def test_a_new_version_replaces_the_note_and_keeps_its_history():
    memory = Memory()
    first = remember(memory, "customer.plan", "Free plan.")
    second = remember(
        memory,
        "customer.plan",
        "Team plan.",
        at=T0 + timedelta(days=3),
        importance=4,
        source="chat-2",
    )
    assert memory.get("customer.plan", now=T0 + timedelta(days=4)) == second
    assert memory.history("customer.plan") == [first, second]
    assert memory.history("nothing") == []
    with pytest.raises(ValueError, match="newer version"):
        remember(memory, "customer.plan", "Older news.", at=T0 + timedelta(days=1))


def test_tasks_expire_facts_and_preferences_do_not():
    assert KINDS == {"fact": None, "preference": None, "task": timedelta(days=7)}
    memory = Memory()
    remember(
        memory, "task.refund", "Refund order 1182 once the parcel is back.", kind="task"
    )
    remember(
        memory, "pref.language", "Prefers answers in Portuguese.", kind="preference"
    )
    remember(memory, "customer.plan", "Team plan.")
    week = T0 + timedelta(days=7)
    assert memory.get("task.refund", now=week - timedelta(seconds=1)) is not None
    assert memory.get("task.refund", now=week) is None
    assert [n.key for n in memory.active(T0)] == [
        "customer.plan",
        "pref.language",
        "task.refund",
    ]
    assert [n.key for n in memory.active(week)] == ["customer.plan", "pref.language"]


def test_forget():
    memory = Memory()
    remember(memory, "customer.plan", "Team plan.")
    assert memory.forget("customer.plan") is True
    assert memory.forget("customer.plan") is False
    assert memory.history("customer.plan") == []


@pytest.mark.parametrize(
    ("fields", "message"),
    [
        ({"key": "Customer Plan"}, "bad key 'Customer Plan'"),
        ({"key": "customer..plan"}, "bad key"),
        ({"key": ".plan"}, "bad key"),
        ({"text": "   "}, "empty text"),
        ({"kind": "secret"}, "unknown kind 'secret'"),
        ({"importance": 0}, "importance must be 1 to 5, got 0"),
        ({"importance": 6}, "importance must be 1 to 5"),
        ({"importance": True}, "importance must be 1 to 5"),
        ({"importance": "3"}, "importance must be 1 to 5"),
        ({"at": datetime(2026, 5, 4)}, "aware datetime"),
    ],
)
def test_bad_notes_are_refused(fields, message):
    values = {
        "key": "customer.plan",
        "text": "Team plan.",
        "kind": "fact",
        "importance": 3,
        "at": T0,
    } | fields
    memory = Memory()
    with pytest.raises(
        ValueError, match=message.replace(".", r"\.").replace("(", r"\(")
    ):
        memory.remember(values.pop("key"), values.pop("text"), source="x", **values)
    assert memory.active(T0) == []


def test_every_problem_is_reported_at_once():
    with pytest.raises(ValueError) as error:
        Memory().remember("Bad Key", "", kind="secret", importance=9, at=T0, source="x")
    assert (
        str(error.value)
        == "bad key 'Bad Key'; empty text; unknown kind 'secret'; importance must be 1 to 5, got 9"
    )


def test_save_and_load_keep_every_version(tmp_path):
    path = tmp_path / "memory.json"
    memory = Memory()
    remember(
        memory,
        "pref.tone",
        "Likes short answers. Ça va?",
        kind="preference",
        importance=2,
    )
    remember(memory, "customer.plan", "Free plan.", at=T0 - timedelta(days=30))
    remember(memory, "customer.plan", "Team plan.", source="chat-9")
    memory.save(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["version"] == 1
    assert [(n["key"], n["text"]) for n in data["notes"]] == [
        ("customer.plan", "Free plan."),
        ("customer.plan", "Team plan."),
        ("pref.tone", "Likes short answers. Ça va?"),
    ]
    assert data["notes"][0]["at"] == "2026-04-04T09:00:00+00:00"
    loaded = Memory.load(path)
    assert loaded.history("customer.plan") == memory.history("customer.plan")
    assert loaded.active(T0) == memory.active(T0)
    assert [p.name for p in tmp_path.iterdir()] == ["memory.json"], (
        "no temporary file left"
    )


def test_load_a_missing_file_or_a_wrong_version(tmp_path):
    assert Memory.load(tmp_path / "none.json").active(T0) == []
    path = tmp_path / "old.json"
    path.write_text('{"version": 2, "notes": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported memory version 2"):
        Memory.load(path)

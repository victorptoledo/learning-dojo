"""Stage 3 contract: a guard that hides what a user may not read, audits denials and filters lists."""

import pytest

from access import Document, Forbidden, Guard, NotFound, User

ANA = User("ana", "acme")
BEA = User("bea", "acme")
ZOE = User("zoe", "acme")
EVE = User("eve", "globex")
SHARED = Document(id="d1", org="acme", owner="ana", shares={"bea": "viewer"})


def test_an_allowed_action_passes_and_is_not_audited():
    guard = Guard()
    guard.require(ANA, "edit", SHARED)
    guard.require(BEA, "read", SHARED)
    assert guard.audit == []


def test_a_reader_who_may_not_edit_gets_forbidden_with_the_reason():
    guard = Guard()
    with pytest.raises(Forbidden) as caught:
        guard.require(BEA, "edit", SHARED)
    assert str(caught.value) == "role viewer cannot edit"


def test_someone_who_may_not_read_gets_not_found_whatever_the_action():
    guard = Guard()
    for user, action in ((ZOE, "read"), (ZOE, "delete"), (EVE, "edit")):
        with pytest.raises(NotFound) as caught:
            guard.require(user, action, SHARED)
        assert str(caught.value) == "document d1 not found"


def test_not_found_looks_the_same_as_a_document_that_does_not_exist():
    guard = Guard()
    with pytest.raises(NotFound) as real:
        guard.require(ZOE, "read", SHARED)
    ghost = Document(id="d1", org="acme", owner="nobody")
    with pytest.raises(NotFound) as missing:
        guard.require(ZOE, "read", ghost)
    assert str(real.value) == str(missing.value)


def test_every_denial_is_audited_with_its_real_reason():
    guard = Guard()
    for user, action in ((BEA, "edit"), (ZOE, "read"), (EVE, "read")):
        with pytest.raises((Forbidden, NotFound)):
            guard.require(user, action, SHARED)
    assert guard.audit == [
        ("bea", "edit", "d1", "role viewer cannot edit"),
        ("zoe", "read", "d1", "not shared"),
        ("eve", "read", "d1", "other organisation"),
    ]


def test_lists_show_only_what_the_user_may_read_in_order():
    docs = [
        Document(id="a", org="acme", owner="bea"),
        Document(id="b", org="acme", owner="ana", shares={"bea": "commenter"}),
        Document(id="c", org="acme", owner="ana"),
        Document(id="d", org="globex", owner="bea"),
        Document(id="e", org="acme", owner="bea", deleted=True),
    ]
    assert Guard().visible(BEA, docs) == ["a", "b", "e"]
    assert Guard().visible(ZOE, docs) == []

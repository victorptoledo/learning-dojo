"""Stage 1 contract: can() decides by organisation, owner, share role and admin, with a reason."""

import pytest

from access import Decision, Document, User, can

ANA = User("ana", "acme")
BEA = User("bea", "acme")
CAIO = User("caio", "acme")
DANI = User("dani", "acme", admin=True)
EVE = User("eve", "globex", admin=True)


def doc(**changes) -> Document:
    base = {"id": "d1", "org": "acme", "owner": "ana", "shares": {"bea": "commenter", "caio": "viewer"}}
    base.update(changes)
    return Document(**base)


def test_the_owner_may_do_everything():
    for action in ("read", "comment", "edit", "share", "delete"):
        assert can(ANA, action, doc()) == Decision(True, "owner")


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        ("viewer", {"read"}),
        ("commenter", {"read", "comment"}),
        ("editor", {"read", "comment", "edit"}),
    ],
)
def test_share_roles(role, allowed):
    document = doc(shares={"bea": role})
    for action in ("read", "comment", "edit", "share", "delete"):
        decision = can(BEA, action, document)
        if action in allowed:
            assert decision == Decision(True, f"shared as {role}")
        else:
            assert decision == Decision(False, f"role {role} cannot {action}")


def test_nobody_else_gets_anything():
    stranger = User("zoe", "acme")
    assert can(stranger, "read", doc()) == Decision(False, "not shared")


def test_admins_read_and_delete_in_their_own_organisation_only():
    assert can(DANI, "read", doc()) == Decision(True, "org admin")
    assert can(DANI, "delete", doc()) == Decision(True, "org admin")
    assert can(DANI, "edit", doc()) == Decision(False, "admins cannot edit")
    assert can(DANI, "share", doc()) == Decision(False, "admins cannot share")


def test_another_organisation_is_always_denied_even_for_its_admin():
    assert can(EVE, "read", doc()) == Decision(False, "other organisation")
    same_id = User("ana", "globex")
    assert can(same_id, "read", doc()) == Decision(False, "other organisation"), "the id alone proves nothing"


def test_any_grant_that_allows_wins():
    document = doc(shares={"dani": "viewer"})
    assert can(DANI, "read", document) == Decision(True, "shared as viewer")
    assert can(DANI, "delete", document) == Decision(True, "org admin")
    assert can(DANI, "edit", document) == Decision(False, "role viewer cannot edit")


def test_a_deleted_document_only_the_owner_can_read():
    deleted = doc(deleted=True)
    assert can(ANA, "read", deleted) == Decision(True, "owner")
    assert can(ANA, "edit", deleted) == Decision(False, "document deleted")
    assert can(BEA, "read", deleted) == Decision(False, "document deleted")
    assert can(DANI, "delete", deleted) == Decision(False, "document deleted")


def test_an_unknown_action_is_a_programming_error():
    with pytest.raises(ValueError):
        can(ANA, "print", doc())


def test_decisions_compare_by_value():
    assert Decision(True, "owner") == Decision(True, "owner")

import pytest
from pii import PiiKind, redact
from rbac import Rbac
from relations import RelationGraph

# Roles


@pytest.fixture
def rbac() -> Rbac:
    return Rbac(
        {
            "viewer": {"documents:read"},
            "editor": {"documents:write"},
            "admin": {"users:manage", "documents:*"},
            "auditor": {"audit:read"},
        },
        {"editor": {"viewer"}, "admin": {"editor"}},
    )


def test_roles_inherit_transitively(rbac):
    assert rbac.allows({"editor"}, "documents:read")
    assert rbac.allows({"admin"}, "documents:read")
    assert not rbac.allows({"viewer"}, "documents:write")


def test_a_wildcard_grants_every_action_on_its_type_only(rbac):
    assert rbac.allows({"admin"}, "documents:delete")
    assert not rbac.allows({"admin"}, "audit:read")
    assert not rbac.allows({"admin"}, "documentsx:read")


def test_any_of_several_roles_is_enough_and_unknown_roles_grant_nothing(rbac):
    assert rbac.allows({"viewer", "auditor"}, "audit:read")
    assert not rbac.allows({"intern"}, "documents:read")
    assert not rbac.allows(set(), "documents:read")


def test_an_inheritance_cycle_is_refused():
    with pytest.raises(ValueError):
        Rbac({"a": {"x:read"}}, {"a": {"b"}, "b": {"c"}, "c": {"a"}})


def test_a_role_reached_by_two_paths_is_not_a_cycle():
    rbac = Rbac(
        {"base": {"x:read"}}, {"top": {"left", "right"}, "left": {"base"}, "right": {"base"}}
    )
    assert rbac.allows({"top"}, "x:read")


# Relationships


@pytest.fixture
def graph() -> RelationGraph:
    return RelationGraph()


def test_owners_are_editors_and_editors_are_viewers_but_not_the_reverse(graph):
    graph.write("document:roadmap", "owner", "user:ana")
    graph.write("document:roadmap", "viewer", "user:carl")
    for relation in ("owner", "editor", "viewer"):
        assert graph.check("document:roadmap", relation, "user:ana")
    assert not graph.check("document:roadmap", "editor", "user:carl")
    assert not graph.check("document:roadmap", "viewer", "user:zoe")


def test_group_members_get_what_the_group_gets(graph):
    graph.write("group:eng", "member", "user:bob")
    graph.write("document:spec", "editor", "group:eng#member")
    assert graph.check("document:spec", "editor", "user:bob")
    assert graph.check("document:spec", "viewer", "user:bob")
    assert not graph.check("document:spec", "owner", "user:bob")


def test_viewers_of_a_parent_folder_view_its_documents_through_nested_folders(graph):
    graph.write("group:eng", "member", "user:bob")
    graph.write("folder:company", "viewer", "group:eng#member")
    graph.write("folder:plans", "parent", "folder:company")
    graph.write("document:roadmap", "parent", "folder:plans")
    assert graph.check("document:roadmap", "viewer", "user:bob")
    assert not graph.check("document:roadmap", "editor", "user:bob")


def test_cycles_in_the_data_terminate(graph):
    graph.write("folder:a", "parent", "folder:b")
    graph.write("folder:b", "parent", "folder:a")
    graph.write("group:x", "member", "group:y#member")
    graph.write("group:y", "member", "group:x#member")
    assert not graph.check("folder:a", "viewer", "user:ana")
    assert not graph.check("group:x", "member", "user:ana")
    graph.write("folder:b", "viewer", "user:ana")
    assert graph.check("folder:a", "viewer", "user:ana")


def test_deleting_a_tuple_revokes_access(graph):
    graph.write("group:eng", "member", "user:bob")
    graph.write("document:spec", "viewer", "group:eng#member")
    graph.delete("group:eng", "member", "user:bob")
    graph.delete("group:eng", "member", "user:nobody")
    assert not graph.check("document:spec", "viewer", "user:bob")


# Personal data

CLASSES = {
    "email": PiiKind.EMAIL,
    "phone": PiiKind.PHONE,
    "name": PiiKind.NAME,
    "taxId": PiiKind.SECRET,
}
RECORD = {
    "id": 42,
    "name": "Ana Souza",
    "email": "ana.souza@example.com",
    "phone": "+55 (11) 98765-4321",
    "taxId": "123.456.789-09",
    "plan": "pro",
}


def test_without_the_scope_fields_are_masked_and_secrets_removed():
    assert list(redact(RECORD, CLASSES, {"orders:read"}).items()) == [
        ("id", 42),
        ("name", "A."),
        ("email", "a***@example.com"),
        ("phone", "***4321"),
        ("plan", "pro"),
    ]


def test_with_pii_read_everything_is_returned_in_a_new_dict():
    redacted = redact(RECORD, CLASSES, {"pii:read"})
    assert redacted == RECORD
    assert redacted is not RECORD


def test_the_input_is_never_changed_and_none_stays_none():
    record = RECORD | {"email": None}
    copy = dict(record)
    redacted = redact(record, CLASSES, set())
    assert record == copy
    assert redacted["email"] is None


def test_odd_values_are_fully_masked():
    odd = {"email": "not-an-email", "phone": "12"}
    assert redact(odd, CLASSES, set()) == {"email": "***", "phone": "***"}

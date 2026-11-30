"""Stage 2 contract: share links with random tokens stored only as SHA-256 hashes."""

import hashlib
from datetime import datetime, timedelta, timezone

import pytest

from access import Decision, Document, ShareLinks

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
DOC = Document(id="d1", org="acme", owner="ana")
OTHER = Document(id="d2", org="acme", owner="ana")


def test_a_link_lets_anyone_with_the_token_read():
    links = ShareLinks()
    token = links.create("d1", "viewer", NOW + timedelta(days=7), NOW)
    assert links.can(token, "read", DOC, NOW) == Decision(True, "link as viewer")
    assert links.can(token, "comment", DOC, NOW) == Decision(False, "role viewer cannot comment")


def test_a_commenter_link():
    links = ShareLinks()
    token = links.create("d1", "commenter", NOW + timedelta(days=1), NOW)
    assert links.can(token, "comment", DOC, NOW) == Decision(True, "link as commenter")
    assert links.can(token, "edit", DOC, NOW) == Decision(False, "role commenter cannot edit")


def test_links_never_grant_editing():
    with pytest.raises(ValueError):
        ShareLinks().create("d1", "editor", NOW + timedelta(days=1), NOW)
    with pytest.raises(ValueError):
        ShareLinks().create("d1", "owner", NOW + timedelta(days=1), NOW)


def test_a_link_expires_within_30_days():
    links = ShareLinks()
    links.create("d1", "viewer", NOW + timedelta(days=30), NOW)
    for expires in (NOW, NOW - timedelta(seconds=1), NOW + timedelta(days=30, seconds=1)):
        with pytest.raises(ValueError):
            links.create("d1", "viewer", expires, NOW)


def test_an_expired_link_stops_working():
    links = ShareLinks()
    token = links.create("d1", "viewer", NOW + timedelta(hours=1), NOW)
    later = NOW + timedelta(hours=1)
    assert links.resolve(token, later) is None
    assert links.can(token, "read", DOC, later) == Decision(False, "invalid or expired link")


def test_tokens_are_long_random_and_stored_only_as_hashes():
    links = ShareLinks()
    tokens = [links.create("d1", "viewer", NOW + timedelta(days=1), NOW) for _ in range(20)]
    assert len(set(tokens)) == 20
    assert all(len(token) >= 32 for token in tokens)
    stored = links.stored_hashes()
    assert sorted(stored) == sorted(hashlib.sha256(t.encode()).hexdigest() for t in tokens)
    for token in tokens:
        assert token not in stored


def test_a_link_is_for_its_document_only():
    links = ShareLinks()
    token = links.create("d1", "viewer", NOW + timedelta(days=1), NOW)
    assert links.can(token, "read", OTHER, NOW) == Decision(False, "link for another document")


def test_unknown_and_revoked_tokens_give_nothing():
    links = ShareLinks()
    token = links.create("d1", "viewer", NOW + timedelta(days=1), NOW)
    assert links.can("made-up", "read", DOC, NOW) == Decision(False, "invalid or expired link")
    links.revoke(token)
    assert links.resolve(token, NOW) is None
    links.revoke("never-existed")


def test_a_deleted_document_is_closed_to_links():
    links = ShareLinks()
    token = links.create("d1", "viewer", NOW + timedelta(days=1), NOW)
    deleted = Document(id="d1", org="acme", owner="ana", deleted=True)
    assert links.can(token, "read", deleted, NOW) == Decision(False, "document deleted")


def test_resolve_returns_what_the_link_grants():
    links = ShareLinks()
    expires = NOW + timedelta(days=2)
    link = links.resolve(links.create("d1", "commenter", expires, NOW), NOW)
    assert (link.document_id, link.role, link.expires_at) == ("d1", "commenter", expires)
